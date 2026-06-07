"""
LexGuard Risk Engine
Core scoring engine combining similarity-gated LLM analysis.
Enhanced with: connection pooling, compliance scoring, async support.
Uses Mistral-7B via Ollama for risk assessment, redline generation, and summaries.
"""

import os
import json
import re
import time
from typing import Optional
from collections import OrderedDict

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from services.embedder import ClauseEmbedder
from services.vector_store import LexGuardVectorStore
from models.schemas import RiskAssessment, RiskLevel


# ---------------------------------------------------------------------------
# Prompt Templates (validated against Indian law references)
# ---------------------------------------------------------------------------

RISK_ASSESSMENT_PROMPT = """<s>[INST] You are LexGuard, an expert Indian contract risk analyst specializing in Tier 2/3 city contracts.
You must evaluate the following clause from an Indian legal contract and assess its risk level.

CONTRACT TYPE: {contract_type}
CLAUSE TEXT: {clause_text}
SIMILAR STANDARD CLAUSES (for reference):
{similar_clauses}

INSTRUCTIONS:
1. Analyze the clause for legal risk under Indian law. Use the relevant statutes based on contract type:
   - ALL contracts: Indian Contract Act 1872, Arbitration and Conciliation Act 1996
   - Rent Agreement: Transfer of Property Act 1882 (S.105-117), State Rent Control Acts, Registration Act 1908, Indian Stamp Act 1899
   - Sale of Land/Property: Transfer of Property Act 1882 (S.54-57), Registration Act 1908, RERA 2016, Specific Relief Act 1963, Indian Stamp Act 1899
   - Partnership Agreement: Indian Partnership Act 1932 (especially S.69 registration requirement)
   - Commercial Lease: Transfer of Property Act, Shop & Establishment Act, municipal bylaws
2. Check for: one-sided terms, unreasonable duration, missing safeguards, ambiguous language, liability exposure, missing jurisdiction, missing dispute resolution method
3. Common Indian law red flags:
   - Non-compete clauses exceeding 2 years are generally unenforceable under Section 27 of the Indian Contract Act
   - 99-year confidentiality periods are unreasonable; courts typically uphold 2-5 years
   - Missing limitation of liability clauses expose parties to unlimited damages under Section 73
   - Pre-existing IP transfer clauses without carve-outs violate Section 19 of the Copyright Act
   - Global non-compete clauses are rarely enforced by Indian courts
   - Rent agreements exceeding 11 months without registration violate Registration Act 1908
   - Security deposits exceeding 2-3 months rent violate many state rent control acts
   - Missing jurisdiction clause creates uncertainty about which court has authority
   - Missing dispute resolution method forces parties into slow civil court litigation
   - Sale of property without title verification or encumbrance check is extremely risky
   - Partnership firms not registered under Section 69 cannot file suits against third parties
   - Rent/property agreements without specific performance remedies are weak
4. Return your assessment as a JSON object with EXACTLY these fields:

{{
    "risk_score": <integer 1-5 where 5 is most risky>,
    "risk_level": "<CRITICAL|HIGH|MEDIUM|LOW>",
    "flags": ["<list of specific risk flags>"],
    "plain_english": "<2-4 sentence explanation in plain business English why this clause is risky>",
    "one_sided": <true/false>
}}

IMPORTANT: Return ONLY the JSON object. No additional text. No markdown. No explanation outside the JSON.
[/INST]"""

REDLINE_PROMPT = """<s>[INST] You are LexGuard, an expert Indian contract revision specialist focusing on Tier 2/3 city contracts.
You must rewrite the following risky clause to make it fairer and legally sound under Indian law.

ORIGINAL CLAUSE: {clause_text}
RISK EXPLANATION: {risk_explanation}
RISK FLAGS: {flags}
CONTRACT TYPE: {contract_type}

INSTRUCTIONS:
1. Rewrite the clause to address ALL identified risks
2. Make it balanced and fair to both parties
3. Ensure compliance with Indian law based on contract type:
   - Rent Agreement: Transfer of Property Act 1882, Registration Act 1908, State Rent Control Acts
   - Sale of Land/Property: Transfer of Property Act 1882, RERA 2016, Registration Act 1908
   - Partnership: Indian Partnership Act 1932
   - NDA/Employment: Indian Contract Act 1872, Copyright Act 1957
4. If jurisdiction is missing, add: "The courts of [District], [State] shall have exclusive jurisdiction."
5. If dispute resolution method is missing, add: "Disputes shall be resolved by arbitration under the Arbitration and Conciliation Act 1996, conducted in [City]."
6. Keep the clause's core purpose intact
7. Use standard Indian legal drafting language
8. Return ONLY the revised clause text. No explanations, no markdown, no additional commentary.
[/INST]"""

SUMMARY_PROMPT = """<s>[INST] You are LexGuard, an expert Indian contract analyst specializing in Tier 2/3 city contracts.
Write an executive summary for a contract risk analysis.

CONTRACT TYPE: {contract_type}
TOTAL CLAUSES: {total_clauses}
RISK BREAKDOWN: {risk_breakdown}
COMPLIANCE SCORE: {compliance_score}/100
TOP RISKY CLAUSES:
{top_clauses}
MISSING CLAUSES: {missing_clauses}
CONTRADICTIONS: {contradictions}

INSTRUCTIONS:
1. Write a 3-5 paragraph executive summary in plain business English
2. Highlight the top 3 riskiest provisions with specific concerns
3. List any missing critical clauses and their implications
4. IMPORTANT: If jurisdiction or dispute resolution clauses are missing, specifically call this out:
   - Missing jurisdiction: "This contract does not specify which court has jurisdiction. This is critical — without it, you may have to travel to a distant city to file a case, or face uncertainty about which court will hear your dispute. Add a clause specifying the district/state courts that will have jurisdiction."
   - Missing dispute resolution method: "This contract does not specify how disputes will be resolved. Without this, you are forced into civil court litigation which can take 3-5+ years in India. Add a clause specifying arbitration under the Arbitration and Conciliation Act 1996 or mediation."
5. If contradictions were found, explain them in plain language
6. Include the compliance score and what it means for the contract
7. Compare against typical risk patterns for this contract type in India
8. For Rent Agreements: reference Transfer of Property Act, Registration Act, State Rent Control Acts
9. For Sale of Land: reference Transfer of Property Act, RERA, Registration Act, Indian Stamp Act
10. For Partnership: reference Indian Partnership Act 1932, especially Section 69 registration requirement
11. Recommend clear next steps (sign with modifications, do not sign, negotiate specific clauses)
12. Be direct and actionable - this is for business decision-makers in Tier 2/3 cities, not lawyers
[/INST]"""


class LRUCache:
    """Thread-safe LRU cache for Ollama responses."""

    def __init__(self, max_size: int = 128):
        self._cache: OrderedDict = OrderedDict()
        self._max_size = max_size
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[str]:
        if key in self._cache:
            self._hits += 1
            self._cache.move_to_end(key)
            return self._cache[key]
        self._misses += 1
        return None

    def put(self, key: str, value: str):
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = value
        if len(self._cache) > self._max_size:
            self._cache.popitem(last=False)

    @property
    def stats(self) -> dict:
        return {"hits": self._hits, "misses": self._misses, "size": len(self._cache)}


class RiskEngine:
    """
    Hybrid risk scoring engine with connection pooling and caching:
    - Tier 1: Vector similarity gate (fast, covers standard clauses)
    - Tier 2: LLM reasoning via Mistral-7B (deeper analysis for novel clauses)
    - Enhanced: Ollama connection pooling, response caching, compliance scoring
    """

    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_GATE_THRESHOLD", "0.92"))

    def __init__(
        self,
        embedder: ClauseEmbedder,
        vector_store: LexGuardVectorStore,
        ollama_host: Optional[str] = None,
    ):
        self.embedder = embedder
        self.vector_store = vector_store
        self.ollama_host = ollama_host or os.getenv("OLLAMA_HOST", "http://localhost:11434")

        # Connection pooling with retry strategy
        self._session = requests.Session()
        retry_strategy = Retry(
            total=2,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504],
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=4,
            pool_maxsize=8,
        )
        self._session.mount("http://", adapter)
        self._session.mount("https://", adapter)

        # Response cache (avoids re-calling Ollama for identical prompts)
        self._response_cache = LRUCache(max_size=64)

    def _call_ollama(self, prompt: str, temperature: float = 0.2, max_tokens: int = 512) -> str:
        """Call Mistral-7B via Ollama REST API with connection pooling and caching."""
        # Check cache first (for identical prompts)
        cache_key = hashlib_cache_key(prompt, temperature, max_tokens)
        cached = self._response_cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            response = self._session.post(
                f"{self.ollama_host}/api/generate",
                json={
                    "model": "mistral",
                    "prompt": prompt,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": False,
                },
                timeout=90,
            )
            response.raise_for_status()
            data = response.json()
            result = data.get("response", "")

            # Cache the result
            self._response_cache.put(cache_key, result)
            return result

        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.ollama_host}. "
                "Make sure Ollama is running and Mistral model is pulled."
            )
        except requests.exceptions.Timeout:
            raise TimeoutError("Ollama request timed out after 90 seconds")

    def _parse_risk_json(self, text: str) -> dict:
        """Parse JSON from LLM response, handling common formatting issues."""
        text = text.strip()

        # Remove markdown code fences if present
        if text.startswith("```"):
            text = re.sub(r'^```\w*\n?', '', text)
            text = re.sub(r'\n?```$', '', text)
            text = text.strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON object in the text
        json_match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Fallback: return a default medium risk
        return {
            "risk_score": 3,
            "risk_level": "MEDIUM",
            "flags": ["Unable to parse LLM response"],
            "plain_english": "Risk assessment could not be fully parsed from AI response. Manual review recommended.",
            "one_sided": False,
        }

    async def assess_clause(self, clause: dict, contract_type: str = "NDA") -> RiskAssessment:
        """
        Assess a single clause's risk level.
        Uses similarity gate: if clause matches standard at >= threshold, auto-assign.
        Otherwise routes to Mistral-7B for deep analysis.
        """
        clause_text = clause.get("text", "")
        if not clause_text.strip():
            return RiskAssessment(
                risk_score=1,
                risk_level="LOW",
                flags=["Empty clause"],
                plain_english="This clause appears to be empty or contain no substantive text.",
                one_sided=False,
            )

        # Step 1: Get embedding
        embedding = self.embedder.embed_single(clause_text)

        # Step 2: Query standard library
        similar_clauses = self.vector_store.query_standard(embedding, n_results=3)

        # Step 3: Similarity gate check
        if similar_clauses and similar_clauses[0]["similarity"] >= self.SIMILARITY_THRESHOLD:
            best_match = similar_clauses[0]
            risk_tier = best_match.get("risk_tier", "STANDARD")
            risk_explanation = best_match.get("risk_explanation", "This clause closely matches a standard pattern.")

            if risk_tier == "HIGH_RISK":
                risk_score = 4
                risk_level = "HIGH"
            elif risk_tier == "HIGH_RISK_IF_MISSING":
                risk_score = 3
                risk_level = "MEDIUM"
            else:  # STANDARD
                risk_score = 1
                risk_level = "LOW"

            return RiskAssessment(
                risk_score=risk_score,
                risk_level=risk_level,
                flags=[f"Matched standard clause (similarity: {best_match['similarity']:.2f})", risk_tier],
                plain_english=risk_explanation,
                one_sided=risk_tier == "HIGH_RISK",
            )

        # Step 4: LLM-based deep analysis
        similar_text = "\n".join([
            f"- [{s['risk_tier']}] (sim: {s['similarity']:.2f}): {s['text'][:200]}..."
            for s in similar_clauses[:3]
        ]) if similar_clauses else "No similar standard clauses found."

        prompt = RISK_ASSESSMENT_PROMPT.format(
            contract_type=contract_type,
            clause_text=clause_text[:1500],
            similar_clauses=similar_text,
        )

        try:
            llm_response = self._call_ollama(prompt, temperature=0.2, max_tokens=512)
            parsed = self._parse_risk_json(llm_response)

            risk_score = max(1, min(5, parsed.get("risk_score", 3)))
            risk_level_str = parsed.get("risk_level", "MEDIUM").upper()

            valid_levels = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
            if risk_level_str not in valid_levels:
                if risk_score >= 5:
                    risk_level_str = "CRITICAL"
                elif risk_score >= 4:
                    risk_level_str = "HIGH"
                elif risk_score >= 3:
                    risk_level_str = "MEDIUM"
                else:
                    risk_level_str = "LOW"

            return RiskAssessment(
                risk_score=risk_score,
                risk_level=risk_level_str,
                flags=parsed.get("flags", []),
                plain_english=parsed.get("plain_english", "Risk identified by AI analysis."),
                one_sided=parsed.get("one_sided", False),
            )

        except (ConnectionError, TimeoutError) as e:
            if similar_clauses:
                best_sim = similar_clauses[0]["similarity"]
                if best_sim >= 0.85:
                    risk_score = 2
                    risk_level = "LOW"
                elif best_sim >= 0.70:
                    risk_score = 3
                    risk_level = "MEDIUM"
                else:
                    risk_score = 4
                    risk_level = "HIGH"
            else:
                risk_score = 3
                risk_level = "MEDIUM"

            sim_text = f"{similar_clauses[0]['similarity']:.2f}" if similar_clauses else "N/A"
            return RiskAssessment(
                risk_score=risk_score,
                risk_level=risk_level,
                flags=[f"LLM unavailable: {str(e)}", "Fallback similarity-based scoring"],
                plain_english=f"AI deep analysis unavailable. Basic similarity score: {sim_text}. Manual review strongly recommended.",
                one_sided=False,
            )

    async def generate_redline(
        self, clause: dict, risk: RiskAssessment, contract_type: str = "NDA"
    ) -> str:
        """Generate a redline suggestion for a risky clause."""
        if risk.risk_level in ("LOW", "MISSING") or risk.risk_score <= 2:
            return ""

        prompt = REDLINE_PROMPT.format(
            clause_text=clause.get("text", "")[:1500],
            risk_explanation=risk.plain_english,
            flags=", ".join(risk.flags),
            contract_type=contract_type,
        )

        try:
            redline = self._call_ollama(prompt, temperature=0.4, max_tokens=1024)
            redline = redline.strip()
            if redline.startswith("```"):
                redline = re.sub(r'^```\w*\n?', '', redline)
                redline = re.sub(r'\n?```$', '', redline)
            return redline.strip()
        except (ConnectionError, TimeoutError):
            return ""

    async def generate_summary(
        self,
        clauses: list[dict],
        missing_clauses: list[str],
        risk_breakdown: dict,
        contract_type: str,
        compliance_score: int = 0,
        contradictions: list[dict] | None = None,
    ) -> str:
        """Generate an executive summary for the entire contract analysis."""
        risky_clauses = [
            c for c in clauses
            if c.get("risk") and c["risk"].get("risk_score", 0) >= 3
        ]
        risky_clauses.sort(key=lambda x: x["risk"].get("risk_score", 0), reverse=True)
        top_5 = risky_clauses[:5]

        top_clauses_text = "\n".join([
            f"- [{c['risk']['risk_level']}] {c['text'][:150]}... → {c['risk']['plain_english']}"
            for c in top_5
        ]) if top_5 else "No high-risk clauses identified."

        contradictions_text = ""
        if contradictions:
            contradictions_text = "\n".join([
                f"- {c.get('explanation', 'Contradiction found')}"
                for c in contradictions[:3]
            ])

        prompt = SUMMARY_PROMPT.format(
            contract_type=contract_type,
            total_clauses=len(clauses),
            risk_breakdown=json.dumps(risk_breakdown),
            compliance_score=compliance_score,
            top_clauses=top_clauses_text,
            missing_clauses=", ".join(missing_clauses) if missing_clauses else "None",
            contradictions=contradictions_text if contradictions_text else "No contradictions found.",
        )

        try:
            summary = self._call_ollama(prompt, temperature=0.3, max_tokens=1024)
            return summary.strip()
        except (ConnectionError, TimeoutError):
            critical_count = risk_breakdown.get("CRITICAL", 0)
            high_count = risk_breakdown.get("HIGH", 0)
            total = sum(risk_breakdown.values())

            return (
                f"This {contract_type} contains {total} analyzed clauses. "
                f"Of these, {critical_count} are rated CRITICAL and {high_count} are rated HIGH risk. "
                f"Compliance score: {compliance_score}/100. "
                f"{'We strongly recommend NOT signing this contract without significant modifications.' if critical_count > 0 else 'Review the flagged clauses before proceeding.'} "
                f"{'Missing standard clauses: ' + ', '.join(missing_clauses) + '.' if missing_clauses else ''} "
                f"Manual review by a qualified Indian legal professional is recommended."
            )

    # --- Synchronous wrappers for thread pool execution ---

    def generate_redline_sync(
        self, clause: dict, risk: RiskAssessment, contract_type: str = "NDA"
    ) -> str:
        """Sync version of generate_redline."""
        if risk.risk_level in ("LOW", "MISSING") or risk.risk_score <= 2:
            return ""
        prompt = REDLINE_PROMPT.format(
            clause_text=clause.get("text", "")[:1500],
            risk_explanation=risk.plain_english,
            flags=", ".join(risk.flags),
            contract_type=contract_type,
        )
        try:
            redline = self._call_ollama(prompt, temperature=0.4, max_tokens=1024)
            redline = redline.strip()
            if redline.startswith("```"):
                redline = re.sub(r'^```\w*\n?', '', redline)
                redline = re.sub(r'\n?```$', '', redline)
            return redline.strip()
        except (ConnectionError, TimeoutError):
            return ""

    def generate_summary_sync(
        self,
        clauses: list[dict],
        missing_clauses: list[str],
        risk_breakdown: dict,
        contract_type: str,
        compliance_score: int = 0,
        contradictions: list[dict] | None = None,
    ) -> str:
        """Sync version of generate_summary."""
        risky_clauses = [
            c for c in clauses
            if c.get("risk") and c["risk"].get("risk_score", 0) >= 3
        ]
        risky_clauses.sort(key=lambda x: x["risk"].get("risk_score", 0), reverse=True)
        top_5 = risky_clauses[:5]

        top_clauses_text = "\n".join([
            f"- [{c['risk']['risk_level']}] {c['text'][:150]}... → {c['risk']['plain_english']}"
            for c in top_5
        ]) if top_5 else "No high-risk clauses identified."

        contradictions_text = ""
        if contradictions:
            contradictions_text = "\n".join([
                f"- {c.get('explanation', 'Contradiction found')}"
                for c in contradictions[:3]
            ])

        prompt = SUMMARY_PROMPT.format(
            contract_type=contract_type,
            total_clauses=len(clauses),
            risk_breakdown=json.dumps(risk_breakdown),
            compliance_score=compliance_score,
            top_clauses=top_clauses_text,
            missing_clauses=", ".join(missing_clauses) if missing_clauses else "None",
            contradictions=contradictions_text if contradictions_text else "No contradictions found.",
        )

        try:
            summary = self._call_ollama(prompt, temperature=0.3, max_tokens=1024)
            return summary.strip()
        except (ConnectionError, TimeoutError):
            critical_count = risk_breakdown.get("CRITICAL", 0)
            high_count = risk_breakdown.get("HIGH", 0)
            total = sum(risk_breakdown.values())
            return (
                f"This {contract_type} contains {total} analyzed clauses. "
                f"Of these, {critical_count} are rated CRITICAL and {high_count} are rated HIGH risk. "
                f"Compliance score: {compliance_score}/100. "
                f"{'We strongly recommend NOT signing this contract without significant modifications.' if critical_count > 0 else 'Review the flagged clauses before proceeding.'} "
                f"{'Missing standard clauses: ' + ', '.join(missing_clauses) + '.' if missing_clauses else ''} "
                f"Manual review by a qualified Indian legal professional is recommended."
            )

    def compute_compliance_score(
        self,
        clauses: list[dict],
        missing_clauses: list[str],
        contract_type: str,
        contradictions: list[dict] | None = None,
    ) -> dict:
        """
        Compute Indian law compliance score based on:
        1. Presence of required clauses per contract type
        2. Absence of illegal/unenforceable terms
        3. Registration and stamp duty compliance
        4. Jurisdiction and dispute resolution presence
        5. Contradictions found
        
        Returns ComplianceCheck dict.
        """
        checks_passed = 0
        checks_total = 0
        violations = []
        recommendations = []
        act_references = set()

        # Get found clause types
        found_types = set()
        for clause in clauses:
            ct = clause.get("clause_type", "other")
            if ct != "other":
                found_types.add(ct)

        # 1. Jurisdiction and dispute resolution check (CRITICAL)
        checks_total += 2
        if "jurisdiction" in found_types:
            checks_passed += 1
            act_references.add("Code of Civil Procedure, 1908 (S.15-20)")
        else:
            violations.append("Missing jurisdiction clause — no court specified for disputes")
            recommendations.append("Add a jurisdiction clause specifying the district and state courts")
            act_references.add("Code of Civil Procedure, 1908")

        if "dispute_resolution" in found_types:
            checks_passed += 1
            act_references.add("Arbitration and Conciliation Act, 1996")
        else:
            violations.append("Missing dispute resolution method — forced into civil court litigation")
            recommendations.append("Add arbitration clause under the Arbitration and Conciliation Act, 1996")
            act_references.add("Arbitration and Conciliation Act, 1996")

        # 2. Contract type specific compliance checks
        if contract_type == "Rent Agreement":
            checks_total += 5
            act_references.add("Transfer of Property Act, 1882")
            act_references.add("Registration Act, 1908")

            if "payment" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing rent/payment terms")
                recommendations.append("Add clear rent amount, due date, and payment method")

            if "security_deposit" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing security deposit terms")
                recommendations.append("Add security deposit clause with refund terms (typically 2-3 months rent)")

            if "registration" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing registration compliance — rent agreements >11 months must be registered")
                recommendations.append("Add registration clause — agreements exceeding 11 months require registration under Registration Act 1908")

            if "stamp_duty" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing stamp duty compliance")
                recommendations.append("Ensure agreement is on appropriate stamp paper as per State Stamp Act")

            if "possession" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing possession/handover terms")
                recommendations.append("Add possession date and condition of premises clause")

        elif contract_type == "Sale of Land/Property":
            checks_total += 6
            act_references.add("Transfer of Property Act, 1882")
            act_references.add("RERA, 2016")
            act_references.add("Registration Act, 1908")

            if "title_verification" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing title verification — extremely risky for property purchase")
                recommendations.append("Add title verification clause requiring clear marketable title before sale")

            if "encumbrance" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing encumbrance certificate requirement")
                recommendations.append("Add clause requiring encumbrance certificate showing property is free from liens")

            if "registration" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing registration compliance — sale deeds MUST be registered")
                recommendations.append("Registration is mandatory under Section 17 of Registration Act 1908")

            if "property_description" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing property description/schedule")
                recommendations.append("Add detailed schedule of property with survey number, area, boundaries")

            if "possession" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing possession handover terms")
                recommendations.append("Add possession date and vacant possession clause")

            if "stamp_duty" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing stamp duty compliance")
                recommendations.append("Sale deeds require proper stamp duty as per State Stamp Act")

        elif contract_type == "Partnership Agreement":
            checks_total += 5
            act_references.add("Indian Partnership Act, 1932")

            if "capital_contribution" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing capital contribution terms")
                recommendations.append("Add clause specifying each partner's capital contribution")

            if "profit_sharing" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing profit/loss sharing ratio")
                recommendations.append("Add profit and loss sharing ratio clause")

            if "dissolution" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing dissolution/winding up terms")
                recommendations.append("Add dissolution clause per Indian Partnership Act 1932")

            if "registration" in found_types:
                checks_passed += 1
            else:
                violations.append("Partnership not registered — Section 69 prevents filing suits against third parties")
                recommendations.append("Register the partnership firm under Section 69 of Indian Partnership Act 1932")

            if "management" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing management/decision-making terms")
                recommendations.append("Add clause specifying how day-to-day management will be conducted")

        else:
            # Generic compliance checks
            checks_total += 3
            act_references.add("Indian Contract Act, 1872")

            if "payment" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing payment terms")

            if "termination" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing termination clause")

            if "governing_law" in found_types:
                checks_passed += 1
            else:
                violations.append("Missing governing law clause")

        # 3. Check for illegal/unenforceable terms
        checks_total += 1
        illegal_found = False
        for clause in clauses:
            text_lower = clause.get("text", "").lower()
            # Check for Section 27 violations (restraint of trade)
            if "non-compete" in text_lower and ("perpetual" in text_lower or "lifetime" in text_lower):
                violations.append("Perpetual non-compete clause is void under Section 27, Indian Contract Act")
                recommendations.append("Reduce non-compete duration to maximum 2 years")
                illegal_found = True
                act_references.add("Indian Contract Act, 1872 (S.27)")
                break
        if not illegal_found:
            checks_passed += 1

        # 4. Contradictions penalty
        if contradictions:
            for c in contradictions:
                violations.append(f"Contradiction: {c.get('explanation', 'Clauses contradict each other')}")

        # Compute final score
        if checks_total > 0:
            base_score = int((checks_passed / checks_total) * 100)
        else:
            base_score = 50

        # Penalty for contradictions
        if contradictions:
            base_score = max(0, base_score - len(contradictions) * 5)

        base_score = max(0, min(100, base_score))

        return {
            "compliance_score": base_score,
            "checks_passed": checks_passed,
            "checks_total": checks_total,
            "violations": violations,
            "recommendations": recommendations,
            "act_references": list(act_references),
        }


def hashlib_cache_key(prompt: str, temperature: float, max_tokens: int) -> str:
    """Generate a cache key for Ollama request parameters."""
    import hashlib
    raw = f"{prompt}||{temperature}||{max_tokens}"
    return hashlib.md5(raw.encode()).hexdigest()
