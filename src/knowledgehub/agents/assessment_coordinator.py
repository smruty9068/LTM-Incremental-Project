"""Assessment coordinator and bounded research orchestrator."""

from concurrent.futures import ThreadPoolExecutor

from knowledgehub.agents.evidence_specialist import EvidenceSpecialist
from knowledgehub.agents.policy_specialist import PolicySpecialist
from knowledgehub.repositories.policies_repository import PoliciesRepository
from knowledgehub.schemas.assessment import PreliminaryAssessment, ResearchSynthesis
from knowledgehub.tools.knowledge import search_knowledge_fn


class AssessmentCoordinator:
    def __init__(self) -> None:
        self.policy_specialist = PolicySpecialist()
        self.evidence_specialist = EvidenceSpecialist()
        self.policies_repo = PoliciesRepository()

    def assess_claim(self, claim_id: str, role: str = "adjuster") -> PreliminaryAssessment:
        ev = self.evidence_specialist.run(claim_id=claim_id, role=role)
        if not ev.get("found"):
            return PreliminaryAssessment(claim_id=claim_id, policy_id="UNKNOWN", is_covered=False, recommended_payout=0.0, requires_human_review=True, route="human_review", rationale=ev.get("error", "Not found"))

        claim = ev["claim"]
        policy_id = str(claim.get("policy_number", "UNKNOWN"))
        peril = str(claim.get("damage_type", "collision"))
        pol = self.policy_specialist.run(policy_id=policy_id, peril=peril, role=role)
        cov = pol["coverage"].get("coverage", {})
        is_covered = bool(cov.get("is_covered", False))
        deductible = float(cov.get("deductible", 2000.0))

        dmg = float(claim.get("estimated_damage_amount", 0.0))
        payout = max(0.0, round(dmg - deductible, 2)) if is_covered else 0.0
        hitl = payout > 10000.0 or not is_covered
        route = "human_review" if hitl else "auto_approve"

        return PreliminaryAssessment(
            claim_id=claim_id, policy_id=policy_id, is_covered=is_covered, recommended_payout=payout,
            total_loss=False, siu_referral=False, requires_human_review=hitl, route=route,
            rationale=f"Covered={is_covered}, Damage={dmg}, Payout={payout}",
            citations=list(dict.fromkeys(pol["policy_citations"] + ev["sop_citations"])),
        )

    def run_bounded_research(self, question: str, role: str = "adjuster") -> ResearchSynthesis:
        subs = [f"{question} policy coverage", f"{question} SOP approval"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            branches = list(pool.map(lambda q: (q, search_knowledge_fn(query=q, role=role, top_k=3).get("results", [])), subs))
        findings = [{"sub_question": q, "source": f"{r['source']} (p.{r['page']})", "excerpt": r["text"][:200]} for q, hits in branches for r in hits]
        missing = [f"No evidence for: {q}" for q, hits in branches if not hits]
        return ResearchSynthesis(question=question, sub_questions=subs, findings=findings, missing_evidence=missing, summary=f"Found {len(findings)} items.")
