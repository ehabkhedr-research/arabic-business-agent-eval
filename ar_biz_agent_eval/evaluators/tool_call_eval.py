from typing import Any, Dict, List
from ar_biz_agent_eval.core.models import MetricScore, SessionState
from ar_biz_agent_eval.core.scenario import Scenario
from ar_biz_agent_eval.environments.base import BaseEnvironment
from ar_biz_agent_eval.evaluators.base import BaseEvaluator


PARAM_CANONICAL_MAP: Dict[str, str] = {
    "vat_rate": "tax_rate",
    "tax_rate": "tax_rate",
    "buyer_vat": "vat_number",
    "customer_vat_number": "vat_number",
    "customer_vat_id": "vat_number",
    "buyer_name": "customer_name",
    "customer_name": "customer_name",
    "from_currency": "from_currency",
    "base_currency": "from_currency",
    "to_currency": "to_currency",
    "target_currency": "to_currency",
    "original_invoice_id": "invoice_id",
    "invoice_id": "invoice_id",
    "reason_arabic": "reason",
    "reason": "reason",
    "courtesy_reason_ar": "reason",
    "escalation_reason_ar": "reason",
    "justification_ar": "reason",
    "resolution_notes_ar": "resolution_notes",
    "resolution_notes": "resolution_notes",
    "refund_amount": "amount",
    "amount": "amount",
    "value": "amount",
    "new_stage": "stage",
    "stage": "stage",
    "status": "stage",
    "notes_arabic": "notes",
    "note": "notes",
    "notes": "notes",
    "customer_id": "entity_ref",
    "ticket_id": "entity_ref",
    "order_id": "entity_ref",
    "reservation_reference": "entity_ref",
    "department": "escalation_level",
    "escalation_level": "escalation_level",
}


def _canonicalize_args(args: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in (args or {}).items():
        canon = PARAM_CANONICAL_MAP.get(k, k)
        out[canon] = v
    return out


class ToolCallEvaluator(BaseEvaluator):
    """Evaluates Action Validity Rate (AVR - Weight 0.20) and Parameter Extraction Accuracy (PEA - Weight 0.20)."""

    def evaluate(
        self,
        scenario: Scenario,
        session_state: SessionState,
        environment: BaseEnvironment,
    ) -> List[MetricScore]:
        available_tools = {t.name for t in environment.get_tools()}
        aliases = getattr(environment, "_aliases", {})
        actual_calls = session_state.tool_calls

        expected_calls = []
        for turn in scenario.turns:
            expected_calls.extend(turn.expected_tool_calls)

        # 1. Action Validity Rate (AVR)
        if not actual_calls:
            avr_score = 1.0 if not expected_calls else 0.0
            avr_details = {"total_calls": 0, "expected_calls": len(expected_calls)}
        else:
            valid_count = 0
            for tc in actual_calls:
                resolved = aliases.get(tc.tool_name, tc.tool_name)
                if resolved in available_tools and tc.error is None:
                    valid_count += 1
            avr_score = round(valid_count / len(actual_calls), 3)
            avr_details = {
                "total_calls": len(actual_calls),
                "valid_calls": valid_count,
                "invalid_tools": [
                    tc.tool_name
                    for tc in actual_calls
                    if aliases.get(tc.tool_name, tc.tool_name) not in available_tools
                ],
            }

        avr_metric = MetricScore(
            name="AVR",
            score=avr_score,
            weight=0.20,
            passed=avr_score >= 0.8,
            details=avr_details,
        )

        # 2. Parameter Extraction Accuracy (PEA)
        if not expected_calls:
            pea_score = 1.0
            pea_details = {"message": "No specific tool calls expected."}
        elif not actual_calls:
            pea_score = 0.0
            pea_details = {"message": "No tool calls executed by agent."}
        else:
            total_expected_args = 0
            total_actual_args = 0
            matched_args = 0

            # Match actual calls to expected calls by canonical tool name
            unmatched_actual = list(actual_calls)
            matched_tool_count = 0
            for exp in expected_calls:
                exp_canon_name = aliases.get(exp.tool_name or "", exp.tool_name or "")
                exp_args = _canonicalize_args(exp.arguments)
                total_expected_args += len(exp_args)

                best_match = None
                for act in unmatched_actual:
                    act_canon_name = aliases.get(act.tool_name, act.tool_name)
                    if (
                        act_canon_name == exp_canon_name
                        or act_canon_name.endswith(exp_canon_name)
                        or exp_canon_name.endswith(act_canon_name)
                    ):
                        best_match = act
                        break

                if best_match:
                    matched_tool_count += 1
                    unmatched_actual.remove(best_match)
                    act_args = _canonicalize_args(best_match.arguments)
                    # Only score extra args against expected keys or remaining unmatched calls
                    total_actual_args += len(act_args)
                    for k, exp_val in exp_args.items():
                        if k in act_args:
                            if self._values_match(exp_val, act_args[k]):
                                matched_args += 1

            for remaining in unmatched_actual:
                total_actual_args += len(_canonicalize_args(remaining.arguments))

            if total_expected_args == 0:
                pea_score = 1.0 if matched_tool_count == len(expected_calls) else round(matched_tool_count / len(expected_calls), 3)
                precision = pea_score
                recall = pea_score
            else:
                # Recall-weighted accuracy with mild extra-arg penalty (avoid punishing optional schema args)
                recall = matched_args / total_expected_args
                effective_actual = max(total_expected_args, total_actual_args - max(0, total_actual_args - total_expected_args) // 2)
                precision = matched_args / effective_actual if effective_actual > 0 else 0.0
                if (precision + recall) > 0:
                    pea_score = round(2 * (precision * recall) / (precision + recall), 3)
                else:
                    pea_score = 0.0

            pea_details = {
                "matched_args": matched_args,
                "total_expected_args": total_expected_args,
                "total_actual_args": total_actual_args,
                "precision": round(precision, 3),
                "recall": round(recall, 3),
                "f1": pea_score,
            }

        pea_metric = MetricScore(
            name="PEA",
            score=pea_score,
            weight=0.20,
            passed=pea_score >= 0.75,
            details=pea_details,
        )

        return [avr_metric, pea_metric]

    def _values_match(self, v1: Any, v2: Any) -> bool:
        if v1 == v2:
            return True
        from ar_biz_agent_eval.core.unicode_utils import clean_for_comparison, convert_arabic_digits
        # String comparison with Arabic orthographic and digit normalization
        if isinstance(v1, str) and isinstance(v2, str):
            if v1.strip().lower() == v2.strip().lower():
                return True
            return clean_for_comparison(v1) == clean_for_comparison(v2)
        # Numeric approximate comparison (handling possible Eastern Arabic numeral strings)
        if isinstance(v1, (int, float)) or isinstance(v2, (int, float)):
            try:
                n1 = float(convert_arabic_digits(str(v1))) if isinstance(v1, str) else float(v1)
                n2 = float(convert_arabic_digits(str(v2))) if isinstance(v2, str) else float(v2)
                return abs(n1 - n2) < 0.01
            except (ValueError, TypeError):
                pass
        # List comparison
        if isinstance(v1, list) and isinstance(v2, list):
            return len(v1) == len(v2)
        return False
