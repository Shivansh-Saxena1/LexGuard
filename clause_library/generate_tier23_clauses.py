"""
LexGuard Tier 2/3 City Clause Library Generator
================================================
Generates 120 clauses for Indian contract risk analysis:
  - Rent Agreement: 50 clauses
  - Sale of Land/Property: 45 clauses
  - Partnership Agreement: 25 clauses

Key focus: Missing jurisdiction and missing dispute resolution detection
(at least 5 HIGH_RISK_IF_MISSING clauses per contract type for these topics)

IDs start from std_371.

References:
  - Transfer of Property Act, 1882
  - Registration Act, 1908
  - Indian Stamp Act, 1899
  - State Rent Control Acts
  - RERA, 2016
  - Indian Partnership Act, 1932
  - Specific Relief Act, 1963
  - Arbitration and Conciliation Act, 1996
  - Easements Act, 1882
"""

import json
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "tier23_clauses.json")

START_ID = 371


def c(id_counter, text, clause_type, risk_tier, risk_explanation, contract_type):
    """Helper to build a clause dict and advance the counter."""
    clause = {
        "id": f"std_{id_counter[0]}",
        "text": text,
        "clause_type": clause_type,
        "risk_tier": risk_tier,
        "risk_explanation": risk_explanation,
        "contract_type": contract_type,
    }
    id_counter[0] += 1
    return clause


def build_rent_agreement_clauses(ic):
    """50 clauses for Rent Agreement in Tier 2/3 cities."""
    clauses = []

    # ── STANDARD clauses (20) ──

    clauses.append(c(ic,
        "The Tenant shall pay monthly rent of INR [amount] to the Landlord on or before the 5th day of each calendar month by bank transfer or registered post to the Landlord's designated bank account. A grace period of five (5) days shall be allowed before any late fee is levied. Late payment shall attract interest at the rate of two percent (2%) per month on the outstanding amount, not exceeding the total outstanding rent.",
        "payment", "STANDARD",
        "Standard rent payment clause with reasonable due date, grace period, and capped late fee. The 2% monthly interest is within acceptable limits and does not constitute a penalty under Section 74 of the Indian Contract Act, 1872.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall pay a security deposit of INR [amount], equivalent to two (2) months' rent, to the Landlord at the time of execution of this Agreement. The security deposit shall be refunded to the Tenant within fifteen (15) days of vacating the premises, after deducting any outstanding rent, unpaid utility bills, and reasonable costs of repairing damage caused by the Tenant beyond normal wear and tear.",
        "payment", "STANDARD",
        "Standard security deposit clause limited to 2 months' rent, compliant with state rent control acts that cap deposits at 2-3 months. The 15-day refund timeline and itemized deduction mechanism are balanced and enforceable.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall be responsible for all structural repairs to the premises including the roof, walls, foundation, and external plumbing. The Tenant shall be responsible for day-to-day maintenance and minor repairs not exceeding INR [amount] per occurrence. The Tenant shall promptly notify the Landlord of any structural defect or damage requiring repair.",
        "maintenance", "STANDARD",
        "Standard repair responsibility allocation. Under Section 108 of the Transfer of Property Act, 1882, the landlord is bound to keep the premises in a tenantable condition. This clause properly allocates structural repairs to the landlord and minor maintenance to the tenant.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "This Agreement shall be for a fixed term of eleven (11) months commencing from the date of execution. Either party may renew this Agreement for a further term upon mutual written consent executed at least thirty (30) days before the expiry of the current term, on such revised terms as may be agreed upon.",
        "termination", "STANDARD",
        "Standard 11-month lease term commonly used in Indian Tier 2/3 cities to avoid mandatory registration under the Registration Act, 1908 for leases exceeding one year. The renewal mechanism with 30-day notice is reasonable and commonly accepted.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not sublet, assign, or otherwise part with possession of the whole or any part of the premises without the prior written consent of the Landlord. Any subletting without consent shall constitute a material breach entitling the Landlord to terminate this Agreement under Section 108 of the Transfer of Property Act, 1882.",
        "subletting", "STANDARD",
        "Standard subletting restriction consistent with Section 108 of the Transfer of Property Act, 1882, which allows the landlord to forfeit the lease if the tenant sublets without consent. Requiring written consent is reasonable and commonly accepted.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Either party may terminate this Agreement by providing one (1) month's prior written notice to the other party. The Landlord may terminate without notice in the event of material breach by the Tenant, including non-payment of rent for two consecutive months, unauthorized subletting, or illegal use of the premises.",
        "termination", "STANDARD",
        "Standard termination with reasonable one-month notice period. The enumerated grounds for termination without notice are specific and consistent with the grounds available under Section 106 of the Transfer of Property Act, 1882.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The premises are described as: [Full address including survey/khasra number, municipal ward, tehsil, district, and state]. The built-up area is [X] square feet as per the municipal approved plan. The premises include [number] rooms, [number] bathrooms, [number] kitchen(s), and [description of common areas/parking if applicable].",
        "property_description", "STANDARD",
        "Standard property description clause with survey/khasra number, municipal ward, and built-up area. Detailed property descriptions are essential for enforceability under the Transfer of Property Act, 1882 and to avoid boundary disputes common in Tier 2/3 cities.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall be responsible for payment of electricity charges as per the meter reading in the Tenant's name or as apportioned, water charges, gas charges, internet/telephone charges, and any other utility charges consumed in the premises during the tenancy period. The Landlord shall ensure that electricity and water connections are functional at the time of handover.",
        "utilities", "STANDARD",
        "Standard utility payment allocation. Placing utility charges on the tenant is the norm in Indian rent agreements. The requirement that the landlord ensure functional connections at handover protects the tenant from inheriting unpaid bills or disconnected services.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall provide the Tenant with vacant and peaceful possession of the premises on the commencement date. The Landlord warrants that the premises are free from any encumbrance, litigation, or dispute and that the Landlord has full legal right and title to let out the premises.",
        "possession", "STANDARD",
        "Standard possession and title warranty clause. Under Section 108 of the Transfer of Property Act, 1882, the landlord is impliedly bound to disclose material defects and ensure the tenant's quiet enjoyment. This clause makes those obligations explicit.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall use the premises solely for residential purposes. The Tenant shall not use the premises for any commercial, industrial, or illegal activity, nor for any purpose that may cause nuisance, annoyance, or danger to neighbours or the surrounding locality.",
        "use", "STANDARD",
        "Standard permitted use clause restricting use to residential purposes. Consistent with municipal zoning laws and Section 108 of the Transfer of Property Act, 1882. Prohibiting commercial use in residential areas is particularly important in Tier 2/3 cities where mixed use may violate municipal bylaws.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Neither party shall be liable for any failure or delay in performing its obligations under this Agreement to the extent that such failure or delay results from a Force Majeure Event, including acts of God, natural disasters, floods, earthquakes, government actions, pandemics, epidemics, or civil unrest, provided that the affected party notifies the other party within seven (7) days of the occurrence of such event.",
        "force_majeure", "STANDARD",
        "Standard force majeure clause. Particularly relevant for Tier 2/3 cities which may be more vulnerable to natural disasters (floods, earthquakes) and infrastructure disruptions. The 7-day notice requirement is reasonable.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "If any provision of this Agreement is held to be invalid, illegal, or unenforceable by a court of competent jurisdiction, the remaining provisions shall continue in full force and effect. The invalid provision shall be modified to the minimum extent necessary to make it valid and enforceable while preserving the parties' original intent.",
        "severability", "STANDARD",
        "Standard severability clause consistent with Section 23 of the Indian Contract Act, 1872. Ensures that one invalid clause does not invalidate the entire rent agreement.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "This Agreement constitutes the entire agreement between the parties with respect to the letting of the premises and supersedes all prior oral or written agreements, representations, and understandings. No amendment shall be valid unless in writing and signed by both parties.",
        "entire_agreement", "STANDARD",
        "Standard entire agreement clause. Prevents disputes based on prior oral agreements, which are common in Tier 2/3 cities where informal arrangements often precede written agreements. Consistent with the Indian Evidence Act, Sections 91-92.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall comply with the rules and regulations of the housing society/resident welfare association (RWA), if applicable, including payment of society maintenance charges as apportioned. The Landlord shall inform the Tenant of all applicable society rules at the time of execution.",
        "house_rules", "STANDARD",
        "Standard compliance clause for housing society/RWA rules. In Tier 2/3 cities, housing societies and RWAs have significant governance over residential properties. Informing the tenant of applicable rules at the outset prevents disputes.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not make any structural alterations, additions, or modifications to the premises without the prior written consent of the Landlord. Non-structural changes such as painting, installing shelves, or minor interior decoration may be made without consent but must be restored to original condition at the end of the tenancy if the Landlord so requires.",
        "alterations", "STANDARD",
        "Standard alteration clause distinguishing between structural (requiring consent) and non-structural changes. Balanced approach that protects the landlord's property while allowing the tenant reasonable customization. Consistent with Section 108 of the Transfer of Property Act, 1882.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The premises are let out as [furnished/unfurnished]. A detailed inventory of all furniture, fixtures, fittings, appliances, and equipment provided with the premises is annexed as Annexure A to this Agreement. The Tenant acknowledges receipt of all items in good working condition and shall return them in similar condition at the end of the tenancy, subject to normal wear and tear.",
        "inventory", "STANDARD",
        "Standard inventory clause with annexure reference. Critical for furnished rental agreements common in Tier 2/3 cities. The 'good working condition' acknowledgment and 'normal wear and tear' exception protect both parties.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall have the right to access the premises for inspection or repair upon twenty-four (24) hours' prior notice to the Tenant, except in cases of emergency. The Landlord shall exercise this right at reasonable hours and with minimum disturbance to the Tenant's quiet enjoyment of the premises.",
        "entry_access", "STANDARD",
        "Standard landlord access clause with 24-hour notice requirement and emergency exception. Respects the tenant's right to quiet enjoyment under Section 108 of the Transfer of Property Act, 1882 while allowing the landlord to maintain the property.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall maintain the premises in a clean and habitable condition and shall not cause any damage beyond normal wear and tear. The Tenant shall promptly inform the Landlord of any damage, leak, or defect that requires repair. The cost of repairing any damage caused by the Tenant's negligence or misuse shall be borne by the Tenant.",
        "maintenance", "STANDARD",
        "Standard tenant maintenance obligation. Complements the landlord's structural repair obligation and is consistent with Section 108 of the Transfer of Property Act, 1882, which requires the tenant to use the property in a tenant-like manner.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not conduct any activity on the premises that is illegal, immoral, or contrary to the laws of India, including but not limited to the Narcotic Drugs and Psychotropic Substances Act, 1985, the Immoral Traffic (Prevention) Act, 1956, or any applicable municipal bye-laws. Any such activity shall entitle the Landlord to terminate this Agreement immediately.",
        "use", "STANDARD",
        "Standard illegal activity prohibition. Essential in Tier 2/3 cities where landlords may be held vicariously liable for illegal activities on their premises under local municipal and criminal law.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall be entitled to one (1) designated parking space as indicated in the Agreement. The parking space shall be used solely for parking a four-wheeler/two-wheeler and shall not be used for storage, commercial activity, or any other purpose. Parking of vehicles in common areas is prohibited.",
        "parking", "STANDARD",
        "Standard parking allocation clause. In Tier 2/3 cities, parking is often a source of disputes in apartment complexes. This clause provides clarity on parking rights and restrictions.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The rent for the initial term shall be INR [amount] per month. The rent may be escalated by a maximum of five percent (5%) per annum upon renewal, subject to mutual agreement. Any rent escalation must be agreed upon in writing by both parties at least thirty (30) days before the commencement of the renewed term.",
        "escalation", "STANDARD",
        "Standard rent escalation clause with a 5% annual cap and mutual agreement requirement. A 5% escalation is reasonable and commonly accepted in Indian Tier 2/3 cities. The requirement for written mutual agreement prevents arbitrary increases by the landlord.",
        "Rent Agreement"))

    # ── HIGH_RISK clauses (10) ──

    clauses.append(c(ic,
        "The Tenant shall pay a security deposit of INR [amount], equivalent to ten (10) months' rent, to the Landlord at the time of execution of this Agreement. The security deposit shall be refunded only after the Tenant vacates the premises and the Landlord has completed a satisfactory inspection, with no interest payable on the deposit during the tenancy period.",
        "payment", "HIGH_RISK",
        "HIGH RISK: A 10-month security deposit is excessive and violates the spirit of state rent control acts across India. Maharashtra Rent Control Act limits deposits, and Karnataka's Rent Act caps it at 2-3 months. Demanding 10 months' deposit is an exploitative practice common in Tier 2/3 cities that puts undue financial burden on tenants.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall pay a security deposit of INR [amount], equivalent to twelve (12) months' rent, to the Landlord. No portion of the security deposit shall be refundable under any circumstances. The Landlord may adjust the security deposit against any claim, including normal wear and tear, at the Landlord's sole discretion.",
        "payment", "HIGH_RISK",
        "CRITICAL RISK: A non-refundable 12-month security deposit is wholly unconscionable and violates multiple state rent control acts. The clause allowing the landlord to adjust against normal wear and tear at their sole discretion effectively means the tenant will never recover the deposit. This is an exploitative practice specifically prevalent in Tier 2/3 cities where tenants have limited bargaining power.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord may evict the Tenant at any time without assigning any reason by providing seven (7) days' written notice. The Tenant shall vacate the premises within the notice period and shall not be entitled to any relief against eviction under any state rent control act or the Transfer of Property Act, 1882.",
        "eviction", "HIGH_RISK",
        "CRITICAL RISK: One-sided eviction clause attempting to override statutory tenant protections under state rent control acts and the Transfer of Property Act, 1882. The 7-day notice period is grossly inadequate. Statutory provisions like Section 106 of the Transfer of Property Act require 15 days' notice for monthly tenancies. Attempting to contract out of rent control protections is void.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not be entitled to any lock-in period and the Landlord may terminate this Agreement at will. However, the Tenant shall be bound by a lock-in period of twenty-four (24) months during which the Tenant may not terminate this Agreement for any reason. If the Tenant vacates during the lock-in period, the Tenant shall forfeit the entire security deposit and pay rent for the remaining lock-in period.",
        "lock_in", "HIGH_RISK",
        "CRITICAL RISK: Asymmetric lock-in period — no lock-in for the landlord but 24 months for the tenant — is grossly one-sided. Forfeiture of the entire security deposit plus rent for the remaining lock-in period is a penalty under Section 74 of the Indian Contract Act, 1872. Such clauses are common in Tier 2/3 cities and exploit tenants' limited options.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord may increase the rent by fifteen percent (15%) per annum or at such higher rate as the Landlord may determine, without the Tenant's consent. The Tenant shall either accept the increased rent or vacate the premises within fifteen (15) days of notice of such increase.",
        "escalation", "HIGH_RISK",
        "HIGH RISK: Uncapped rent escalation with a 'pay or vacate' ultimatum is one-sided. While reasonable escalation (5-8% annually) is standard, 15% plus discretionary increases exceed what is reasonable under the Transfer of Property Act, 1882. This effectively forces the tenant to accept any increase or face eviction.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant waives all rights under the applicable State Rent Control Act, the Transfer of Property Act, 1882, and any other law for the time being in force that provides protection to tenants. The Tenant agrees that the Landlord may recover possession of the premises without following the procedure prescribed by law.",
        "eviction", "HIGH_RISK",
        "CRITICAL RISK: Attempting to waive statutory tenant protections is void ab initio. State rent control acts provide non-waivable protections that cannot be contracted out of. The Transfer of Property Act, 1882 also provides mandatory protections. This clause is unenforceable but its presence indicates an exploitative agreement.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall have the right to disconnect electricity, water, or other essential utilities to the premises if the Tenant is in arrears of rent for any period. The Tenant shall not be entitled to any compensation for such disconnection.",
        "utilities", "HIGH_RISK",
        "HIGH RISK: Self-help eviction through utility disconnection is illegal. Indian courts have consistently held that landlords cannot use utility disconnection as a means of recovering possession or enforcing rent payment. This constitutes an unfair trade practice and may attract criminal liability under the Indian Penal Code.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall bear the entire cost of all repairs, maintenance, and renovations to the premises, including structural repairs, plumbing, electrical work, and painting, throughout the tenancy period. The Landlord shall have no obligation to maintain or repair the premises.",
        "maintenance", "HIGH_RISK",
        "HIGH RISK: Shifting all repair and maintenance costs to the tenant, including structural repairs, contradicts Section 108 of the Transfer of Property Act, 1882, which imposes an obligation on the landlord to keep the property in a tenantable condition. This clause is common in Tier 2/3 cities and exploits tenants who have no alternative.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not be entitled to any easement rights over the common areas, passages, staircases, or terrace of the building. The Landlord may restrict or deny access to any common area at any time without notice.",
        "easement", "HIGH_RISK",
        "HIGH RISK: Denying easement rights to common areas that are necessary for the tenant's use of the premises is unreasonable. Under the Easements Act, 1882, easements of necessity arise by prescription and cannot be unilaterally revoked. This clause attempts to override statutory easement rights.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "In the event of any dispute, the Landlord may directly approach the police or take possession of the premises by force without following any legal procedure. The Tenant waives all rights to seek relief against such action in any court of law.",
        "eviction", "HIGH_RISK",
        "CRITICAL RISK: Authorizing forcible possession and waiving legal remedies is illegal and unconstitutional. Self-help eviction is prohibited under Indian law. The Protection of Women from Domestic Violence Act, 2005 and state rent control acts also protect against unlawful dispossession. This clause encourages criminal action.",
        "Rent Agreement"))

    # ── HIGH_RISK_IF_MISSING clauses (20) — includes 5+ jurisdiction/dispute_resolution ──

    clauses.append(c(ic,
        "This Agreement shall be registered under the provisions of the Registration Act, 1908 within four (4) months of execution, where the term of the lease exceeds one year. The parties shall bear the registration costs as follows: Landlord [X]% and Tenant [Y]%. The Landlord shall be responsible for presenting the document before the Sub-Registrar of [district/tehsil].",
        "registration", "HIGH_RISK_IF_MISSING",
        "REGISTRATION - CRITICAL IF MISSING: Under Section 17 of the Registration Act, 1908, leases for a term exceeding one year must be registered. An unregistered lease for over one year is inadmissible as evidence under Section 49 of the Registration Act and does not create any interest in the property. In Tier 2/3 cities, parties often skip registration to avoid stamp duty, creating significant legal risk.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "This Agreement shall be stamped in accordance with the Indian Stamp Act, 1899, as applicable in the State of [state name], and any amendment thereto. The party responsible for payment of stamp duty as per state law shall ensure that the Agreement is duly stamped before execution. An inadequately stamped agreement is inadmissible as evidence under Section 35 of the Indian Stamp Act, 1899.",
        "stamp_duty", "HIGH_RISK_IF_MISSING",
        "STAMP DUTY COMPLIANCE - CRITICAL IF MISSING: Under Section 35 of the Indian Stamp Act, 1899, an unstamped or inadequately stamped instrument cannot be admitted as evidence in court. This is a critical risk in Tier 2/3 cities where parties often execute agreements on insufficient stamp paper. The penalty for insufficient stamping can be up to 10 times the deficient duty.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Any dispute, controversy, or claim arising out of or relating to this Agreement, including the existence, validity, interpretation, performance, breach, or termination thereof, shall be settled first by mutual negotiation between the parties for a period of thirty (30) days. If unresolved, the dispute shall be referred to arbitration in accordance with the Arbitration and Conciliation Act, 1996, conducted by a sole arbitrator appointed mutually by the parties. The venue of arbitration shall be [city name], and proceedings shall be conducted in [English/Hindi/local language].",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "DISPUTE RESOLUTION METHOD - CRITICAL IF MISSING: Without a dispute resolution clause, rent disputes must be resolved through civil courts which have backlogs of 3-5 years in Tier 2/3 cities. The state rent control acts provide for Rent Controllers/Tribunals, but these may not cover all disputes. Arbitration under the Arbitration and Conciliation Act, 1996 provides a faster, more accessible alternative.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "This Agreement shall be governed by and construed in accordance with the laws of India. Subject to the jurisdiction of the Rent Controller/Tribunal under the applicable State Rent Control Act, the courts of [district name, state] shall have exclusive jurisdiction over all disputes arising out of this Agreement.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "JURISDICTION - CRITICAL IF MISSING: Without a jurisdiction clause, determining which court has jurisdiction over rent disputes can be contentious. In Tier 2/3 cities, properties may fall under different district courts or rent tribunals. Specifying the district court and acknowledging rent tribunal jurisdiction prevents forum disputes and delays.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The parties agree that any dispute regarding the amount, refund, or deduction from the security deposit shall be resolved by arbitration in accordance with the Arbitration and Conciliation Act, 1996. The Landlord shall provide an itemized statement of all deductions from the security deposit within seven (7) days of the Tenant vacating the premises.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "SECURITY DEPOSIT DISPUTE RESOLUTION - CRITICAL IF MISSING: Security deposit disputes are the most common rent dispute in Tier 2/3 cities. Without a specific dispute resolution mechanism, tenants must approach civil courts to recover deposits, which is costly and time-consuming. An itemized deduction statement is essential for transparency.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Any dispute regarding eviction, possession, or the Tenant's right to continue in occupation shall be subject to the exclusive jurisdiction of the Rent Controller/Appropriate Authority under the [State] Rent Control Act. The parties shall not approach any civil court without first exhausting the remedy before the Rent Controller, except where the Rent Control Act does not apply.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "EVICTION JURISDICTION - CRITICAL IF MISSING: Without specifying that eviction disputes fall under the Rent Controller, the landlord may file directly in civil court, bypassing the specialised tribunal. State Rent Control Acts establish Rent Controllers with exclusive jurisdiction over eviction matters. In Tier 2/3 cities, failure to specify this can lead to the tenant being dragged to distant courts.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Any dispute arising out of this Agreement that is not subject to the jurisdiction of the Rent Controller shall be subject to the exclusive jurisdiction of the courts of [district, state]. The parties expressly agree that no other court within or outside India shall have jurisdiction over such disputes.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "EXCLUSIVE CIVIL COURT JURISDICTION - CRITICAL IF MISSING: Without exclusive jurisdiction, either party could file a suit in any court where they believe jurisdiction exists, leading to forum shopping. In Tier 2/3 cities, properties near district borders could fall under multiple courts. Exclusive jurisdiction prevents parallel proceedings and conflicting orders.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall indemnify the Tenant against any claims, losses, or damages arising from defects in the premises, including structural defects, that existed prior to the commencement of the tenancy and were not disclosed to the Tenant. The Tenant shall indemnify the Landlord against claims arising from the Tenant's use of the premises in violation of this Agreement.",
        "indemnity", "HIGH_RISK_IF_MISSING",
        "INDEMNITY - CRITICAL IF MISSING: Without mutual indemnification, neither party has clear contractual recourse for losses caused by the other. In Tier 2/3 cities, structural defects and poor construction quality are common, making the landlord's indemnity for pre-existing defects particularly important.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "In the event of the Landlord selling or transferring the premises during the tenancy period, the purchaser shall be bound by the terms of this Agreement for the remaining term. The Tenant's rights under this Agreement shall not be affected by any change in ownership, in accordance with Section 109 of the Transfer of Property Act, 1882.",
        "possession", "HIGH_RISK_IF_MISSING",
        "PROTECTION ON SALE - CRITICAL IF MISSING: Without this clause, a new owner may seek to evict the tenant. Section 109 of the Transfer of Property Act, 1882 protects tenants upon transfer of landlord's interest, but an explicit clause provides greater certainty. This is critical in Tier 2/3 cities where property sales during tenancy are common.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall have the right to quiet enjoyment and possession of the premises throughout the tenancy period without interference from the Landlord, except as expressly permitted under this Agreement or by law. The Landlord shall not harass, coerce, or intimidate the Tenant to vacate the premises.",
        "possession", "HIGH_RISK_IF_MISSING",
        "QUIET ENJOYMENT - CRITICAL IF MISSING: The right to quiet enjoyment is implied under Section 108 of the Transfer of Property Act, 1882, but an explicit clause is essential in Tier 2/3 cities where landlord harassment and intimidation to force eviction is a documented problem. Without this clause, the tenant's remedy for harassment is limited.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "This Agreement may be renewed for successive terms upon mutual written agreement executed at least thirty (30) days before expiry. The rent for the renewed term shall be mutually agreed upon, provided that any increase shall not exceed ten percent (10%) of the existing rent. If either party does not wish to renew, written notice shall be given at least one (1) month before expiry.",
        "renewal", "HIGH_RISK_IF_MISSING",
        "RENEWAL TERMS - CRITICAL IF MISSING: Without a renewal clause, the tenant has no right to continue beyond the initial term and must renegotiate from scratch. In Tier 2/3 cities, the absence of renewal terms often results in landlords demanding excessive rent increases as a condition for renewal. A capped escalation during renewal provides protection.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord warrants that the premises are in a habitable and tenantable condition at the time of handing over possession, with all essential utilities (water, electricity, sanitation) functional. The Landlord shall provide a condition report at the time of handover documenting the state of the premises, including any existing damage or defects.",
        "possession", "HIGH_RISK_IF_MISSING",
        "PROPERTY CONDITION - CRITICAL IF MISSING: Without a condition report and habitability warranty at handover, the tenant may be held responsible for pre-existing damage. Under Section 108 of the Transfer of Property Act, 1882, the landlord is bound to disclose material defects. A condition report is essential in Tier 2/3 cities where properties may have hidden defects.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "All notices under this Agreement shall be in writing and shall be deemed sufficiently served if sent by registered post with acknowledgment due, or by hand delivery with acknowledgment, to the address specified in this Agreement. Email notices shall be valid if acknowledged by the recipient.",
        "notice", "HIGH_RISK_IF_MISSING",
        "NOTICE PROVISION - IMPORTANT IF MISSING: Without a notice clause, there is no clear mechanism for termination notices, rent demands, or repair requests. In Tier 2/3 cities, informal verbal notices are common and lead to disputes. A written notice requirement creates a verifiable record.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The parties agree that any dispute concerning the ascertainment and payment of rent, arrears of rent, or the rate of rent shall be determined by the Rent Controller or competent authority under the applicable State Rent Control Act before any civil suit is filed. The decision of the Rent Controller shall be binding subject to statutory appeal.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "RENT DISPUTE RESOLUTION - CRITICAL IF MISSING: Without specifying the Rent Controller's jurisdiction over rent determination disputes, parties may waste time and money in civil courts. State Rent Control Acts vest the power to fix fair rent in the Rent Controller. In Tier 2/3 cities, landlords often demand arbitrary increases; the Rent Controller provides an accessible forum for tenants to challenge such demands.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The parties agree that no suit, prosecution, or other legal proceeding shall be instituted in any court outside the State of [state name] with respect to any matter arising under this Agreement. The parties waive any right to initiate proceedings in a foreign jurisdiction.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "ANTI-FOREIGN JURISDICTION - CRITICAL IF MISSING: Without this clause, either party could attempt to initiate proceedings in another state or foreign jurisdiction, creating access barriers. In Tier 2/3 cities, the weaker party (usually the tenant) may be forced to litigate in an inconvenient or expensive forum. This clause ensures disputes are resolved locally where the property is situated.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "In the event of a dispute regarding repairs, maintenance obligations, or the habitability of the premises, either party may refer the matter to a mutually agreed independent surveyor or engineer whose report shall be binding on both parties. The cost of the surveyor shall be shared equally between the parties.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "REPAIR/Maintenance DISPUTE RESOLUTION - CRITICAL IF MISSING: Without an expert determination mechanism for repair and habitability disputes, parties must rely on courts which lack technical expertise. In Tier 2/3 cities, disputes over who bears repair costs are extremely common. An independent surveyor provides a faster, cheaper, and technically competent resolution.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "Any interim or urgent relief sought by either party pending the resolution of a dispute through arbitration or court proceedings shall be sought from the courts of [district, state] only. The parties agree that no application for interim relief shall be filed in any other court.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "INTERIM RELIEF JURISDICTION - CRITICAL IF MISSING: Without specifying the court for interim relief, either party could seek urgent orders (such as injunctions against eviction or attachment of property) from any court. Under Section 9 of the Arbitration and Conciliation Act, 1996, interim relief applications must be made to a specific court. In Tier 2/3 cities, this prevents forum shopping for favorable interim orders.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Landlord shall not be entitled to claim any right of re-entry or forfeiture of the lease for any breach by the Tenant unless the Landlord has first given the Tenant a written notice specifying the breach and providing the Tenant a reasonable period of not less than fifteen (15) days to remedy the breach, in accordance with the proviso to Section 108 of the Transfer of Property Act, 1882.",
        "termination", "HIGH_RISK_IF_MISSING",
        "REMEDY PERIOD BEFORE FORFEITURE - CRITICAL IF MISSING: Without a cure period, the landlord may seek immediate forfeiture for any breach, however minor. The proviso to Section 108 of the Transfer of Property Act, 1882 requires that the tenant be given a reasonable opportunity to remedy the breach before the lease is forfeited. This protection is especially critical in Tier 2/3 cities where landlords may use minor breaches as a pretext for eviction.",
        "Rent Agreement"))

    clauses.append(c(ic,
        "The Tenant shall not be liable for any diminution in the value of the premises caused by act of God, enemy action, or the wrongful act of strangers, and shall be entitled to an abatement of rent proportionate to the portion of the premises rendered unfit for use, in accordance with Section 108(d) of the Transfer of Property Act, 1882.",
        "force_majeure", "HIGH_RISK_IF_MISSING",
        "RENT ABATEMENT FOR UNFIT PREMISES - CRITICAL IF MISSING: Without this clause, the tenant must pay full rent even when part of the premises is destroyed or rendered unusable by events beyond their control. Section 108(d) of the Transfer of Property Act, 1882 provides for proportionate rent abatement. In Tier 2/3 cities prone to flooding, structural collapse, or other damage, this protection is essential.",
        "Rent Agreement"))

    return clauses


def build_sale_of_land_clauses(ic):
    """45 clauses for Sale of Land/Property in Tier 2/3 cities."""
    clauses = []

    # ── STANDARD clauses (18) ──

    clauses.append(c(ic,
        "The property being sold is described as: [Full address including survey/khasra number, gut number, plot number, municipal ward, tehsil, taluka, district, and state]. The total area is [X] square feet/square meters/bighas/acres as per the revenue records and municipal approved plan. The property boundaries are: North — [description], South — [description], East — [description], West — [description].",
        "property_description", "STANDARD",
        "Standard property description clause with revenue record references, area measurement, and boundary details. Detailed property descriptions with survey/khasra/gut numbers are essential for enforceability under the Transfer of Property Act, 1882 and to avoid boundary disputes common in Tier 2/3 cities.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor warrants that the Vendor has good, marketable, and absolute title to the property free from all encumbrances, charges, liens, attachments, and claims whatsoever. The Vendor shall provide all original title documents, including prior conveyance deeds, gift deeds, wills, succession certificates, and partition deeds, to the Purchaser at the time of execution.",
        "title_verification", "STANDARD",
        "Standard title guarantee clause. Marketable title is a fundamental requirement under the Transfer of Property Act, 1882, particularly Section 55 which defines the rights and liabilities of buyers and sellers. The requirement to produce original title documents is essential for due diligence.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall deliver vacant possession of the property to the Purchaser on or before the date of registration of the conveyance deed. The property shall be free from all occupants, tenants, licensees, and encroachments at the time of delivery of possession.",
        "possession", "STANDARD",
        "Standard possession delivery clause. Under Section 55 of the Transfer of Property Act, 1882, the seller is bound to give the buyer possession of the property. Ensuring vacant possession at registration is critical in Tier 2/3 cities where unauthorized occupants and encroachments are common.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The total consideration for the sale of the property is INR [amount]. The payment shall be made as follows: (a) Earnest money of INR [amount] upon execution of this Agreement; (b) INR [amount] upon registration of the conveyance deed; (c) Balance INR [amount] upon delivery of vacant possession. All payments shall be made by bank draft or RTGS/NEFT.",
        "payment", "STANDARD",
        "Standard payment schedule with staggered payments linked to milestones. The tripartite structure (earnest money, registration, possession) is standard practice in Indian property transactions. Requiring bank transfers creates an audit trail essential under the Income Tax Act, 1961 and anti-money laundering requirements.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall produce an encumbrance certificate from the Sub-Registrar's office for the past thirty (30) years (or from the date of the last registered document, whichever is later) certifying that the property is free from all encumbrances, mortgages, charges, and attachments.",
        "encumbrance", "STANDARD",
        "Standard encumbrance certificate requirement. A 30-year encumbrance certificate is the norm in Indian property transactions to establish clear title. This is particularly important in Tier 2/3 cities where land records may be poorly maintained and unregistered mortgages are common.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall obtain all necessary permissions, consents, and NOCs required for the sale, including: (a) NOC from the housing society/authority; (b) Permission under the Urban Land (Ceiling and Regulation) Act, 1976, if applicable; (c) NOC from mortgagee, if the property is mortgaged; (d) Permission of the competent authority under any applicable land reform legislation.",
        "registration", "STANDARD",
        "Standard consent and NOC requirement clause. Multiple permissions may be required for property transfer in Tier 2/3 cities depending on the nature of the land (agricultural, residential, tribal land). Failure to obtain required permissions can render the sale void.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The conveyance deed shall be registered under the Registration Act, 1908 within four (4) months of execution before the Sub-Registrar of [district/tehsil] having jurisdiction over the property. The stamp duty and registration charges shall be borne as follows: Vendor [X]%, Purchaser [Y]%, in accordance with the applicable state law.",
        "registration", "STANDARD",
        "Standard registration clause. Under Section 17 of the Registration Act, 1908, conveyance deeds must be registered. Unregistered conveyance is invalid and inadmissible as evidence. The 4-month timeline is prescribed by Section 23 of the Registration Act.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall indemnify the Purchaser against all losses, damages, costs, and expenses arising from any defect in the Vendor's title, any encumbrance not disclosed at the time of sale, or any claim by a third party to the property. This indemnity shall survive the completion of the sale.",
        "indemnity", "STANDARD",
        "Standard indemnity clause protecting the purchaser against title defects. Under Section 55(1)(g) of the Transfer of Property Act, 1882, the seller is bound to indemnify the buyer against encumbrances not disclosed at the time of sale. Survival of the indemnity after completion is critical for the buyer's protection.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor guarantees that the property is not subject to any acquisition proceedings under the Land Acquisition Act, 1894, the Right to Fair Compensation and Transparency in Land Acquisition, Rehabilitation and Resettlement Act, 2013, or any state land acquisition legislation. The Vendor shall disclose any notice or intimation received from any government authority regarding acquisition or requisition of the property.",
        "title_verification", "STANDARD",
        "Standard anti-acquisition warranty. In Tier 2/3 cities, land acquisition for infrastructure projects, highways, and industrial corridors is common. Purchasing land under acquisition proceedings results in the purchaser receiving compensation instead of the land, which may be far below market value.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor warrants that the property is not in violation of any applicable town planning scheme, zoning regulation, or building bye-law. The Vendor shall provide approved building plans and completion certificates, where applicable, issued by the municipal authority.",
        "title_verification", "STANDARD",
        "Standard compliance warranty. In Tier 2/3 cities, unauthorized constructions and deviations from approved plans are widespread. Without this warranty, the purchaser may inherit liability for demolition or regularization, which can be costly and uncertain.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Purchaser shall be entitled to all easements, rights of way, and appurtenances currently enjoyed by the Vendor in relation to the property, including rights of way through access roads, rights to use common areas, and rights to water from existing sources.",
        "easement", "STANDARD",
        "Standard easement continuation clause. Under the Easements Act, 1882, easements that are apparent and continuous pass with the property. This clause is critical in Tier 2/3 cities where access roads and water sources may be informal and based on long-standing use rather than documented rights.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The property boundaries shall be demarcated and verified by a licensed surveyor prior to registration of the conveyance deed. The surveyor's report shall be binding on both parties. Any discrepancy between the actual area and the area stated in this Agreement exceeding two percent (2%) shall entitle the Purchaser to a proportionate reduction in the consideration.",
        "boundaries", "STANDARD",
        "Standard boundary demarcation and area verification clause. Boundary disputes are among the most common property disputes in Tier 2/3 cities, often arising from discrepancies between revenue records, municipal records, and actual possession. A surveyor's report provides an objective basis for resolving such disputes.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "Neither party shall be liable for any failure or delay in performing its obligations under this Agreement due to a Force Majeure Event, including acts of God, natural disasters, government actions, pandemics, war, or civil unrest, provided that the affected party notifies the other party within seven (7) days and uses reasonable efforts to mitigate the impact.",
        "force_majeure", "STANDARD",
        "Standard force majeure clause. Particularly relevant for property transactions in Tier 2/3 cities where natural disasters, government acquisition orders, or civil disturbances can disrupt the transaction timeline.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "If any provision of this Agreement is held to be invalid, illegal, or unenforceable, the remaining provisions shall continue in full force and effect. The invalid provision shall be modified to the minimum extent necessary to make it valid and enforceable while preserving the parties' original intent.",
        "severability", "STANDARD",
        "Standard severability clause consistent with Section 23 of the Indian Contract Act, 1872. Ensures that one invalid clause does not invalidate the entire sale agreement.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "This Agreement constitutes the entire agreement between the parties and supersedes all prior oral or written agreements. No amendment shall be valid unless in writing and signed by both parties.",
        "entire_agreement", "STANDARD",
        "Standard entire agreement clause. In Tier 2/3 cities, property transactions are often preceded by extensive oral negotiations and informal agreements. This clause prevents those prior discussions from overriding the written agreement.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall pay all existing property tax, water tax, and other municipal dues up to the date of registration. The Purchaser shall be liable for all such dues from the date of registration onwards.",
        "payment", "STANDARD",
        "Standard property tax and municipal dues allocation. In Tier 2/3 cities, unpaid property taxes are common and can result in attachment of the property by municipal authorities. Clear allocation prevents the purchaser from inheriting the vendor's tax liabilities.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall ensure that all utility connections (electricity, water, gas) are in the Vendor's name and free from any outstanding dues at the time of handover. The Vendor shall assist the Purchaser in transferring all such connections to the Purchaser's name within thirty (30) days of registration.",
        "utilities", "STANDARD",
        "Standard utility transfer clause. In Tier 2/3 cities, utility connections may be in the names of prior owners or unauthorized persons. Transferring connections to the purchaser's name is essential for uninterrupted service and compliance.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "All notices under this Agreement shall be in writing and delivered by registered post with acknowledgment due or by hand delivery with acknowledgment to the addresses specified herein.",
        "notice", "STANDARD",
        "Standard notice clause. Essential for property transactions where written communication creates a verifiable record for potential litigation or registration purposes.",
        "Sale of Land/Property"))

    # ── HIGH_RISK clauses (9) ──

    clauses.append(c(ic,
        "The Vendor sells the property on an 'as-is-where-is' basis with no warranty as to title, boundaries, area, structural condition, or fitness for any purpose. The Purchaser has inspected the property and accepts it in its current condition. The Vendor shall not be liable for any defect, encumbrance, or deficiency whatsoever.",
        "title_verification", "HIGH_RISK",
        "CRITICAL RISK: An 'as-is-where-is' clause with complete disclaimer of title warranty is extremely dangerous for the purchaser. Under Section 55(1)(g) of the Transfer of Property Act, 1882, the seller is bound to disclose material defects. This clause attempts to contract out of the seller's fundamental obligations and leaves the purchaser with no recourse if the title is defective or the property is encumbered.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Purchaser shall be responsible for removing all existing occupants, tenants, and encroachments from the property at the Purchaser's own cost and risk. The Vendor makes no representation regarding the occupancy status of the property and shall not be liable for any costs or delays in obtaining vacant possession.",
        "possession", "HIGH_RISK",
        "HIGH RISK: Shifting the burden of evicting occupants to the purchaser is one-sided and creates significant risk. Under state rent control acts, evicting tenants is difficult and time-consuming. The vendor should deliver vacant possession as part of the sale. This clause is common in Tier 2/3 cities where occupied properties are sold at a discount.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Purchaser shall pay the entire consideration in cash. No part of the consideration shall be paid by cheque, bank draft, or electronic transfer. The parties agree not to report this transaction to any government authority beyond the minimum required for registration.",
        "payment", "HIGH_RISK",
        "CRITICAL RISK: Requiring cash payment for property transactions violates the Income Tax Act, 1961 (Section 269SS and 269T), the Prevention of Money Laundering Act, 2002, and RBI guidelines. Cash transactions above INR 2 lakhs are prohibited under Section 269SS. This clause indicates an attempt at tax evasion and money laundering, both criminal offences.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor reserves the right to cancel this Agreement and forfeit the entire earnest money if the Purchaser fails to complete the sale for any reason, including inability to arrange financing. The Purchaser shall have no right to a refund of any payments made, regardless of the reason for non-completion.",
        "termination", "HIGH_RISK",
        "HIGH RISK: Automatic forfeiture of earnest money without any distinction between wilful default and circumstances beyond the purchaser's control is one-sided. Under Section 74 of the Indian Contract Act, 1872, courts will only enforce genuine pre-estimates of loss. Forfeiture of the entire amount regardless of actual loss is likely to be treated as a penalty.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The consideration stated in this Agreement is INR [amount]. However, the actual consideration agreed between the parties is INR [higher amount]. The difference shall be paid in cash separately and shall not be mentioned in any document. The registered document shall reflect only the stated consideration.",
        "payment", "HIGH_RISK",
        "CRITICAL RISK: Under-reporting of property value to save on stamp duty and capital gains tax is illegal. Under Section 50C of the Income Tax Act, 1961, the stamp duty value is deemed to be the full value of consideration if it exceeds the declared value. This clause documents a criminal conspiracy to defraud the revenue, which is a punishable offence.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Purchaser shall bear all costs of the transaction, including stamp duty, registration charges, legal fees, broker's commission, and the Vendor's legal costs, regardless of what is prescribed by state law or custom.",
        "payment", "HIGH_RISK",
        "HIGH RISK: Shifting all transaction costs to the purchaser, including the vendor's legal costs, is one-sided. State stamp duty laws and local customs typically prescribe the division of stamp duty and registration costs. Requiring the purchaser to bear the vendor's legal costs is unusual and unfair.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall not be responsible for obtaining any completion certificate, occupancy certificate, or building approval from the municipal authority. The Purchaser accepts the property with full knowledge that it may be unauthorized or deviate from approved plans and shall bear all consequences of regularization or demolition.",
        "registration", "HIGH_RISK",
        "HIGH RISK: Selling property without mandatory municipal approvals and shifting all risk to the purchaser is dangerous. In Tier 2/3 cities, unauthorized constructions are common and face demolition risk. Without completion and occupancy certificates, the property may be ineligible for utility connections, financing, or insurance.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor may assign this Agreement to any third party without the Purchaser's consent. The Purchaser may not assign this Agreement without the Vendor's prior written consent, which may be withheld at the Vendor's sole discretion.",
        "assignment", "HIGH_RISK",
        "HIGH RISK: One-sided assignment clause. The vendor can assign to any party (including a competing claimant) while the purchaser is locked in. This creates asymmetrical risk, especially if the vendor assigns to a party who cannot deliver title or possession.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall not be liable for any latent defects in the property, including structural defects, foundation issues, or termite damage, whether or not the Vendor was aware of such defects. The Purchaser expressly waives all claims against the Vendor for any such defects.",
        "indemnity", "HIGH_RISK",
        "HIGH RISK: Attempting to exclude liability for latent defects that the vendor was aware of is unconscionable. Under Section 55(1)(g) of the Transfer of Property Act, 1882, the seller is bound to disclose material defects that the buyer could not discover with ordinary care. Waiving this right is particularly dangerous in Tier 2/3 cities where construction quality is often poor.",
        "Sale of Land/Property"))

    # ── HIGH_RISK_IF_MISSING clauses (18) — includes 5+ jurisdiction/dispute_resolution ──

    clauses.append(c(ic,
        "This Agreement and the conveyance deed shall be stamped in accordance with the Indian Stamp Act, 1899, as applicable in the State of [state name]. The party responsible for stamp duty as per state law shall ensure adequate stamping. An inadequately stamped conveyance deed is inadmissible as evidence under Section 35 of the Indian Stamp Act, 1899 and cannot be registered.",
        "stamp_duty", "HIGH_RISK_IF_MISSING",
        "STAMP DUTY COMPLIANCE - CRITICAL IF MISSING: Without a stamp duty compliance clause, there is a risk that the conveyance deed may be executed on insufficient stamp paper to save costs. An inadequately stamped deed cannot be registered under the Registration Act, 1908 and is inadmissible as evidence. The penalty can be up to 10 times the deficient duty. This is a critical risk in Tier 2/3 cities.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall provide the Purchaser with a title search report and legal opinion from a qualified advocate confirming the Vendor's absolute and marketable title to the property, free from all encumbrances. The title search shall cover a minimum period of thirty (30) years or from the date of the earliest available document, tracing the chain of title through all prior transactions.",
        "title_verification", "HIGH_RISK_IF_MISSING",
        "TITLE SEARCH - CRITICAL IF MISSING: Without a title search and legal opinion, the purchaser has no independent verification of the vendor's title. In Tier 2/3 cities, title defects — including unregistered prior sales, partition disputes, co-ownership claims, and government land encroachment — are common. A 30-year title search is the minimum standard for establishing clear title.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor warrants that the sale is compliant with the Real Estate (Regulation and Development) Act, 2016 (RERA) where applicable, and that the project is registered with the [State] Real Estate Regulatory Authority. The Vendor shall provide the RERA registration number and all required disclosures to the Purchaser prior to execution.",
        "registration", "HIGH_RISK_IF_MISSING",
        "RERA COMPLIANCE - CRITICAL IF MISSING: Under RERA 2016, sale of plots, apartments, and buildings in projects where the land area exceeds 500 sq. meters or the number of apartments exceeds 8 must be registered with the State RERA authority. Non-compliance can result in the sale being challenged and penalties up to 10% of the project cost. This is especially critical in Tier 2/3 cities where RERA awareness is low.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "Any dispute, controversy, or claim arising out of or relating to this Agreement or the conveyance deed, including disputes regarding title, possession, payment, or breach, shall be settled first by mediation conducted by a mutually agreed mediator for a period of thirty (30) days. If unresolved, the dispute shall be referred to arbitration in accordance with the Arbitration and Conciliation Act, 1996, conducted by a sole arbitrator. The venue of arbitration shall be [city name] and proceedings shall be in [English/Hindi/local language].",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "DISPUTE RESOLUTION - CRITICAL IF MISSING: Without a dispute resolution clause, property disputes must be resolved through civil courts which have backlogs of 5-10 years in Tier 2/3 cities. Property disputes are among the most litigated matters in India. Mediation followed by arbitration under the Arbitration and Conciliation Act, 1996 provides a significantly faster and more cost-effective alternative.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "This Agreement shall be governed by and construed in accordance with the laws of India. The courts of [district name, state] shall have exclusive jurisdiction over all disputes arising out of this Agreement. The parties agree that the courts in whose jurisdiction the property is situated shall have exclusive jurisdiction over disputes relating to title, possession, and specific performance.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "JURISDICTION - CRITICAL IF MISSING: Without a jurisdiction clause, property disputes could be filed in any court where the defendant resides or carries on business, which may be far from where the property is located. Under Section 16 of the Civil Procedure Code, 1908, suits relating to immovable property should be filed where the property is situated. An explicit clause removes any ambiguity and prevents forum shopping.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "Any dispute regarding title to the property or the Vendor's right to sell shall be subject to the exclusive jurisdiction of the civil court having jurisdiction over the area in which the property is situated, in accordance with Section 16 of the Civil Procedure Code, 1908. The parties shall not approach any other court or tribunal in respect of title disputes.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "TITLE DISPUTE JURISDICTION - CRITICAL IF MISSING: Title disputes must be heard by the court where the property is situated under Section 16 of the CPC, 1908. Without this clause, a vendor could file a suit in a distant court, forcing the purchaser to litigate far from the property. In Tier 2/3 cities, this creates access barriers and increases costs.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "Any dispute regarding the payment schedule, earnest money, or completion of the sale transaction shall be resolved by arbitration in accordance with the Arbitration and Conciliation Act, 1996. The arbitrator shall have the power to grant specific performance of the Agreement as an interim measure under Section 17 of the Arbitration and Conciliation Act, 1996.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "PAYMENT DISPUTE RESOLUTION - CRITICAL IF MISSING: Payment disputes in property transactions are common and require speedy resolution. Without an arbitration clause with specific performance powers, the purchaser must approach civil courts for specific performance under the Specific Relief Act, 1963, which can take years. The power to grant specific performance as an interim measure is crucial for protecting the purchaser's interest.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "Any RERA-related dispute or claim, including claims for delay compensation, defective construction, or violation of RERA provisions, shall be filed before the [State] Real Estate Regulatory Authority. The parties agree that the RERA Authority shall have exclusive jurisdiction over such matters, and no civil court shall have jurisdiction to entertain any such dispute under Section 79 of RERA, 2016.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "RERA JURISDICTION - CRITICAL IF MISSING: Under Section 79 of RERA, 2016, no civil court has jurisdiction over matters that the RERA Authority or the Appellate Tribunal is empowered to determine. Without this clause, the purchaser may waste time and money filing in civil court only to have the suit dismissed for lack of jurisdiction. In Tier 2/3 cities, RERA awareness is low and this clause is essential.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The parties agree that the Purchaser shall be entitled to seek specific performance of this Agreement under Section 10 of the Specific Relief Act, 1963 in the event of the Vendor's breach or refusal to complete the sale. The Vendor acknowledges that monetary damages would not be an adequate remedy for breach of this Agreement.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "SPECIFIC PERFORMANCE RIGHT - CRITICAL IF MISSING: Without an explicit specific performance clause, the purchaser may be limited to monetary damages, which are often inadequate in property transactions where each piece of land is unique. Under Section 10 of the Specific Relief Act, 1963, specific performance is available as a remedy, but an explicit clause strengthens the purchaser's position. In Tier 2/3 cities, vendors may attempt to resell the property to a higher bidder; specific performance prevents this.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The parties agree that any dispute regarding encumbrances, third-party claims, or adverse possession shall be resolved by arbitration. Pending arbitration, the Purchaser shall be entitled to seek interim protection from the courts of [district, state], including injunctions against alienation or encumbrance of the property.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "ENCUMBRANCE DISPUTE RESOLUTION - CRITICAL IF MISSING: Without a mechanism for resolving encumbrance disputes, the purchaser may have to file a civil suit while the vendor continues to deal with the property. In Tier 2/3 cities, third-party claims and adverse possession are common. An arbitration clause with interim protection ensures the property is preserved pending resolution.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor warrants that the property is not subject to any pre-emption right (shuffa/right of first refusal) under any personal law, customary law, or co-ownership arrangement. If any pre-emption right exists, the Vendor shall obtain a relinquishment deed from the pre-emptor prior to registration of the conveyance deed.",
        "title_verification", "HIGH_RISK_IF_MISSING",
        "PRE-EMPTION RIGHT - CRITICAL IF MISSING: Under Muslim personal law (shuffa) and certain customary laws in Tier 2/3 cities, co-owners and neighbours may have a right of pre-emption. Without this warranty, the purchaser may face a claim from a pre-emptor after the sale, which can result in the sale being set aside. This is a significant risk in areas with mixed communities.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall deliver all original title documents, tax receipts, sanctioned building plans, completion certificates, and previous agreements to the Purchaser at the time of registration. The Vendor shall also provide a signed letter of authority for the Purchaser to apply for mutation of names in the revenue records.",
        "possession", "HIGH_RISK_IF_MISSING",
        "DOCUMENT DELIVERY - CRITICAL IF MISSING: Without a clause requiring delivery of all original documents, the vendor may retain critical title documents, preventing the purchaser from establishing title or obtaining financing. Mutation of names in revenue records is essential in Tier 2/3 cities for establishing the purchaser's title in government records.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "In the event of any breach of this Agreement by the Vendor, including failure to deliver possession or clear title, the Purchaser shall be entitled to specific performance and/or damages, including the cost of alternative accommodation, cost of financing, and loss of opportunity, as measurable damages under Section 73 of the Indian Contract Act, 1872.",
        "indemnity", "HIGH_RISK_IF_MISSING",
        "BREACH REMEDIES - CRITICAL IF MISSING: Without specific breach remedies, the purchaser's recourse is limited to general damages which may be difficult to quantify and prove. In Tier 2/3 cities, vendors often breach by selling to a higher bidder or failing to deliver possession. Specifying the types of recoverable damages strengthens the purchaser's position.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The parties agree that no court outside the State of [state name] shall have jurisdiction over any dispute arising from this Agreement. Any proceeding initiated in a foreign jurisdiction shall be void and unenforceable.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "ANTI-FOREIGN JURISDICTION - CRITICAL IF MISSING: Without this clause, a party (particularly a non-resident Indian vendor) could attempt to initiate proceedings abroad, creating access barriers for the local party. Property situated in India must be governed by Indian law and adjudicated by Indian courts. This is especially important in Tier 2/3 cities where NRIs are common sellers.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Vendor shall execute and register the conveyance deed within [X] days of receipt of the full consideration. If the Vendor fails to do so, the Purchaser may obtain a decree of specific performance from the court and register the conveyance deed based on such decree under Section 38 of the Specific Relief Act, 1963.",
        "registration", "HIGH_RISK_IF_MISSING",
        "CONVEYANCE DEED OBLIGATION - CRITICAL IF MISSING: Without a timeline for execution and registration of the conveyance deed, the vendor may indefinitely delay registration after receiving payment. Under the Transfer of Property Act, 1882 and Registration Act, 1908, only a registered conveyance transfers title. In Tier 2/3 cities, vendors sometimes accept payment but delay registration to solicit higher offers.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The Purchaser shall have the right to inspect the property at reasonable times prior to registration and delivery of possession. The Vendor shall not make any alterations, additions, or constructions on the property after execution of this Agreement without the Purchaser's written consent.",
        "possession", "HIGH_RISK_IF_MISSING",
        "INSPECTION AND ALTERATION PROHIBITION - CRITICAL IF MISSING: Without an inspection right and alteration prohibition, the vendor may alter the property (including removing fixtures, making unauthorized constructions, or allowing further encroachments) between agreement and registration. In Tier 2/3 cities, such interference is common.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "The parties agree that any dispute arising out of this Agreement shall be subject to the exclusive jurisdiction of the courts of [district, state], and no application for interim relief, attachment, or injunction shall be filed in any other court. Interim relief pending arbitration shall be sought under Section 9 of the Arbitration and Conciliation Act, 1996 from the Principal Civil Court of [district].",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "INTERIM RELIEF JURISDICTION - CRITICAL IF MISSING: Without specifying the court for interim relief applications under Section 9 of the Arbitration and Conciliation Act, 1996, either party could seek injunctions or attachment orders from any court. In Tier 2/3 cities near district or state borders, this could lead to conflicting orders. Exclusive jurisdiction for interim relief prevents forum shopping.",
        "Sale of Land/Property"))

    clauses.append(c(ic,
        "All notices under this Agreement shall be in writing and delivered by registered post with acknowledgment due to the addresses specified herein. Notices regarding breach, termination, or specific performance shall also be served by hand delivery with acknowledgment.",
        "notice", "HIGH_RISK_IF_MISSING",
        "NOTICE PROVISION - CRITICAL IF MISSING: Without a notice clause, there is no clear mechanism for communicating breach, demanding specific performance, or serving legal notices. In Tier 2/3 cities, property transactions often involve parties in different locations, and a reliable notice mechanism is essential for preserving legal rights.",
        "Sale of Land/Property"))

    return clauses


def build_partnership_agreement_clauses(ic):
    """25 clauses for Partnership Agreement focused on Tier 2/3 family businesses."""
    clauses = []

    # ── STANDARD clauses (10) ──

    clauses.append(c(ic,
        "The partners shall contribute capital to the firm as follows: Partner A — INR [amount] in cash and/or [description of assets]; Partner B — INR [amount] in cash and/or [description of assets]; Partner C — INR [amount] in cash and/or [description of assets]. Additional capital contributions shall be made by mutual written agreement of all partners.",
        "payment", "STANDARD",
        "Standard capital contribution clause. Under Section 13 of the Indian Partnership Act, 1932, a partner's share in the firm is determined by the partnership deed. Specifying each partner's contribution is essential for determining profit-sharing ratios and ownership stakes, particularly in family businesses in Tier 2/3 cities.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The net profits and losses of the firm shall be shared among the partners in the following ratio: Partner A — [X]%; Partner B — [Y]%; Partner C — [Z]%. If no ratio is specified, profits and losses shall be shared equally among all partners, in accordance with Section 13(b) of the Indian Partnership Act, 1932.",
        "payment", "STANDARD",
        "Standard profit and loss sharing clause. Section 13(b) of the Indian Partnership Act, 1932 provides for equal sharing in the absence of an express agreement. Specifying the ratio is critical for family businesses where contributions (financial and non-financial) may vary among partners.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The business of the firm shall be carried on by all partners or by any one or more of them acting with the consent of all partners, in accordance with Section 12(a) of the Indian Partnership Act, 1932. Each partner shall participate in the conduct of the business, provided that routine day-to-day operations may be managed by any partner without consulting the others.",
        "management", "STANDARD",
        "Standard management clause consistent with Section 12(a) of the Indian Partnership Act, 1932, which provides that partners may carry on the business with mutual consent. The distinction between routine and major decisions is practical for family businesses where senior family members typically handle operations.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The banking account of the firm shall be maintained with [Bank name, branch]. The account shall be operated by any [two/more] of the following partners: [names]. All cheques, drafts, and other instruments shall be signed by the authorized signatories. No partner shall withdraw any amount from the bank account except for legitimate business purposes.",
        "banking", "STANDARD",
        "Standard banking clause. Joint operation of bank accounts by two or more partners provides a check against unauthorized withdrawals. This is particularly important in Tier 2/3 cities family businesses where personal and business finances may be intermingled.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "No partner shall be entitled to remuneration for acting in the partnership business, unless otherwise agreed in writing by all partners. This is consistent with Section 13(a) of the Indian Partnership Act, 1932, which provides that a partner is not entitled to remuneration unless the partnership deed provides otherwise.",
        "payment", "STANDARD",
        "Standard no-remuneration clause consistent with Section 13(a) of the Indian Partnership Act, 1932. In family businesses, partners often draw monthly drawings rather than formal salaries. This clause preserves flexibility while complying with the Act.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "A new partner may be admitted to the firm only with the consent of all existing partners, in accordance with Section 31 of the Indian Partnership Act, 1932. The incoming partner shall not be liable for any act of the firm done before the date of admission.",
        "termination", "STANDARD",
        "Standard admission clause consistent with Section 31 of the Indian Partnership Act, 1932. The requirement of unanimous consent is critical in family businesses to prevent outsiders from being admitted without family consensus. The protection against prior liabilities is a statutory right of the incoming partner.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "A partner may retire from the firm by giving not less than [thirty (30)] days' written notice to all other partners. Upon retirement, the retiring partner's share shall be valued and settled in accordance with the method specified in this Agreement. The retiring partner or the continuing partners may dissolve the firm upon retirement if they so elect, in accordance with Section 32 of the Indian Partnership Act, 1932.",
        "termination", "STANDARD",
        "Standard retirement clause consistent with Section 32 of the Indian Partnership Act, 1932. In family businesses, retirement often coincides with succession planning. Specifying the notice period and valuation method prevents disputes during retirement.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Proper books of account shall be maintained at the principal place of business or at such other place as the partners may determine. The books shall be open to inspection by any partner or their agent during business hours. Annual accounts shall be prepared and signed by all partners within three (3) months of the close of each financial year.",
        "accounts", "STANDARD",
        "Standard accounts clause. Under Section 35 of the Indian Partnership Act, 1932, every partner has a right of access to the books. In Tier 2/3 cities family businesses, maintaining formal books of account is often neglected. This clause creates a contractual obligation to maintain proper accounts and ensure transparency.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The firm shall be registered with the Registrar of Firms of the State of [state name] under the Indian Partnership Act, 1932. The partners shall execute and file the requisite statement in the prescribed form within the time prescribed by the Act. Any change in the constitution of the firm shall be similarly notified to the Registrar.",
        "registration", "STANDARD",
        "Standard registration clause. Under Section 69 of the Indian Partnership Act, 1932, an unregistered firm cannot file a suit to enforce a right arising from a contract. Registration is critical for Tier 2/3 businesses that may need to enforce contracts or recover debts through courts.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "If any provision of this Agreement is held to be invalid, illegal, or unenforceable, the remaining provisions shall continue in full force and effect. The invalid provision shall be modified to the minimum extent necessary to make it valid and enforceable.",
        "severability", "STANDARD",
        "Standard severability clause consistent with Section 23 of the Indian Contract Act, 1872. Ensures that one invalid clause does not invalidate the entire partnership deed.",
        "Partnership Agreement"))

    # ── HIGH_RISK clauses (5) ──

    clauses.append(c(ic,
        "The Managing Partner shall have the sole and exclusive right to manage the business of the firm and make all decisions without consulting the other partners. The other partners shall have no right to participate in the management or decision-making of the firm and shall be bound by all decisions of the Managing Partner.",
        "management", "HIGH_RISK",
        "HIGH RISK: Completely excluding partners from management participation contradicts the fundamental principle of partnership under Section 12(a) of the Indian Partnership Act, 1932, which gives every partner the right to take part in the conduct of the business. This clause is common in Tier 2/3 family businesses where the dominant family member excludes others from decision-making.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "A partner may retire or withdraw from the firm only with the unanimous written consent of all other partners. No partner shall have the right to retire without consent, regardless of the notice period given. A partner who ceases to be a partner without consent shall forfeit their entire capital contribution and share in the firm.",
        "termination", "HIGH_RISK",
        "HIGH RISK: Denying a partner the right to retire is a form of involuntary servitude. Under Section 32 of the Indian Partnership Act, 1932, a partner can retire with notice where the partnership is at will. Forfeiture of capital contribution and share upon 'unauthorized' retirement is a penalty under Section 74 of the Indian Contract Act, 1872.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The Managing Partner may draw any amount from the firm's bank account without the signature or consent of any other partner. The Managing Partner may use firm funds for personal purposes provided such use is accounted for in the firm's books.",
        "banking", "HIGH_RISK",
        "HIGH RISK: Allowing one partner to unilaterally operate the bank account and use firm funds for personal purposes is a fundamental breach of fiduciary duty under Section 24 of the Indian Partnership Act, 1932, which provides that partners are bound to account for any benefit derived from partnership property. In Tier 2/3 family businesses, such clauses enable financial abuse.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The profit-sharing ratio may be altered by the Managing Partner at any time without the consent of the other partners. The Managing Partner's decision on the profit-sharing ratio for any financial year shall be final and binding.",
        "payment", "HIGH_RISK",
        "HIGH RISK: Unilateral right to alter profit-sharing contradicts the principle of mutual consent underlying the Indian Partnership Act, 1932. Under Section 13(b), the profit-sharing ratio is a fundamental term that can only be altered with the consent of all partners. This clause enables the dominant partner to appropriate a disproportionate share of profits.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "No partner shall be entitled to inspect the books of account, financial statements, or any other records of the firm without the prior written consent of the Managing Partner. The Managing Partner may refuse inspection at their sole discretion.",
        "accounts", "HIGH_RISK",
        "HIGH RISK: Denying the right to inspect books contradicts Section 35 of the Indian Partnership Act, 1932, which provides that every partner has a right of access to and inspection of the books. This is a non-waivable statutory right. This clause is common in Tier 2/3 family businesses to conceal financial irregularities.",
        "Partnership Agreement"))

    # ── HIGH_RISK_IF_MISSING clauses (10) — includes 5+ jurisdiction/dispute_resolution ──

    clauses.append(c(ic,
        "The firm shall be registered under the Indian Partnership Act, 1932, with the Registrar of Firms, [state name]. The partners acknowledge that under Section 69 of the Indian Partnership Act, 1932, an unregistered firm (and its partners) cannot institute any suit to enforce a right arising from a contract, nor can a partner sue the firm or other partners for enforcement of rights under the partnership deed, until the firm is registered.",
        "registration", "HIGH_RISK_IF_MISSING",
        "PARTNERSHIP REGISTRATION (SECTION 69) - CRITICAL IF MISSING: Section 69 of the Indian Partnership Act, 1932 imposes a severe disability on unregistered firms: they cannot sue to enforce contractual rights. This means an unregistered firm cannot recover debts from third parties, and partners cannot sue each other for breach of the partnership deed. In Tier 2/3 cities, many family businesses operate as unregistered partnerships, exposing them to this critical risk.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Any dispute, controversy, or claim arising between the partners, or between a partner and the firm, including disputes regarding profit-sharing, management decisions, capital contributions, retirement, dissolution, or accounts, shall be settled first by mediation conducted by a mutually agreed mediator for a period of thirty (30) days. If unresolved, the dispute shall be referred to arbitration in accordance with the Arbitration and Conciliation Act, 1996. The venue of arbitration shall be [city name], and proceedings shall be in [English/Hindi/local language].",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "DISPUTE RESOLUTION - CRITICAL IF MISSING: Without a dispute resolution clause, partnership disputes must be resolved through civil courts which have backlogs of 3-7 years in Tier 2/3 cities. Partnership disputes — particularly in family businesses — involve emotional and relational complexities that are better addressed through mediation first, followed by arbitration if mediation fails. The Arbitration and Conciliation Act, 1996 provides a faster, more private, and less adversarial forum.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "This Agreement shall be governed by and construed in accordance with the Indian Partnership Act, 1932, and the laws of India. The courts of [district name, state] shall have exclusive jurisdiction over all disputes arising out of this Agreement.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "JURISDICTION - CRITICAL IF MISSING: Without a jurisdiction clause, partnership disputes could be filed in any court where a defendant resides or the firm carries on business, which may be multiple cities if the firm has branches. In Tier 2/3 cities, this creates uncertainty and may force parties to litigate in distant courts. Specifying exclusive jurisdiction ensures disputes are resolved in a convenient forum.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Any dispute regarding the dissolution of the firm, settlement of accounts, or distribution of assets upon dissolution shall be subject to the exclusive jurisdiction of the District Court having jurisdiction over the principal place of business of the firm, in accordance with Section 43 of the Indian Partnership Act, 1932. The parties agree that no other court shall entertain such disputes.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "DISSOLUTION JURISDICTION - CRITICAL IF MISSING: Under Section 43 of the Indian Partnership Act, 1932, dissolution and account settlement matters fall under the jurisdiction of the court where the firm's principal place of business is situated. Without this clause, a dissenting partner could file dissolution proceedings in a different court, causing confusion and delay. In Tier 2/3 cities, family disputes often lead to dissolution claims in distant courts.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Any dispute between the partners regarding the interpretation or operation of the profit-sharing ratio, capital contribution obligations, or the valuation of a retiring or deceased partner's share shall be resolved by a chartered accountant mutually appointed by the partners. The chartered accountant's determination shall be final and binding, subject only to a right of appeal to the arbitrator appointed under this Agreement.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "ACCOUNTING DISPUTE RESOLUTION - CRITICAL IF MISSING: Without a specific mechanism for resolving accounting and valuation disputes, partners must rely on civil courts which lack financial expertise. In family businesses in Tier 2/3 cities, disputes over profit calculations and share valuations are the most common and contentious. A chartered accountant's determination provides a technically competent and faster resolution.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Any dispute regarding the admission of a new partner, retirement of a partner, or expulsion of a partner under Section 33 of the Indian Partnership Act, 1932 shall be resolved by arbitration in accordance with the Arbitration and Conciliation Act, 1996. No partner shall be expelled except by a majority vote and in good faith, as required by Section 33.",
        "dispute_resolution", "HIGH_RISK_IF_MISSING",
        "ADMISSION/RETIREMENT/EXPULSION DISPUTE RESOLUTION - CRITICAL IF MISSING: Disputes about who can join or leave the partnership are fundamental to its continuity. Under Section 33 of the Indian Partnership Act, 1932, expulsion must be in good faith and by majority. Without an arbitration mechanism for these disputes, a wrongfully expelled partner must approach civil courts for relief, which takes years. In Tier 2/3 family businesses, wrongful expulsion is common.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "The parties agree that no suit or legal proceeding arising out of this Agreement shall be instituted in any court outside the State of [state name]. Any proceeding initiated in a court outside the specified jurisdiction shall be void and subject to objection under Section 20-21 of the Civil Procedure Code, 1908.",
        "jurisdiction", "HIGH_RISK_IF_MISSING",
        "ANTI-EXTERNAL JURISDICTION - CRITICAL IF MISSING: Without this clause, a partner who moves to another state (common for NRIs or those who relocate) could initiate proceedings in a distant court. In Tier 2/3 cities, partners often belong to the same family and may be spread across different states. This clause ensures all disputes are resolved locally where the firm operates.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Upon dissolution, the firm's assets shall be applied first to payment of firm debts and liabilities to third parties, then to repayment of each partner's capital contribution, and finally to distribution of surplus among partners in their profit-sharing ratio, in accordance with Section 48 of the Indian Partnership Act, 1932.",
        "dissolution", "HIGH_RISK_IF_MISSING",
        "DISSOLUTION AND SETTLEMENT - CRITICAL IF MISSING: Without a clause specifying the order of application of assets upon dissolution, Section 48 of the Indian Partnership Act, 1932 applies by default, but partners may dispute the order or attempt to claim priority for their contributions. An explicit clause aligned with Section 48 prevents disputes during the emotionally charged dissolution process common in family businesses.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Proper books of account shall be maintained at the principal place of business and shall be open to inspection by any partner or their agent during business hours. Annual accounts shall be prepared as of 31st March each year and signed by all partners within three (3) months of the close of the financial year. A copy of the annual accounts shall be furnished to each partner within fifteen (15) days of preparation.",
        "accounts", "HIGH_RISK_IF_MISSING",
        "ACCOUNTS AND INSPECTION RIGHTS - CRITICAL IF MISSING: Without a contractual obligation to maintain and share annual accounts, the managing partner may withhold financial information. Section 35 of the Indian Partnership Act, 1932 grants inspection rights but does not require proactive sharing. In Tier 2/3 family businesses, non-managing partners are often kept in the dark about finances. An obligation to furnish annual accounts ensures transparency.",
        "Partnership Agreement"))

    clauses.append(c(ic,
        "Upon the death of a partner, the deceased partner's estate shall be entitled to the deceased partner's share in the firm, determined as of the date of death. The surviving partners may elect to continue the firm or dissolve it. If the firm continues, the deceased partner's share shall be settled within six (6) months of death, in accordance with Section 37 of the Indian Partnership Act, 1932, either by payment of the capital and share of profits or by a valuation method agreed upon in this Agreement.",
        "termination", "HIGH_RISK_IF_MISSING",
        "DEATH OF PARTNER - CRITICAL IF MISSING: Without a clause addressing the death of a partner, the partnership may be deemed dissolved by operation of law. Section 37 of the Indian Partnership Act, 1932 provides that the deceased partner's estate is entitled to the share or profits, but without an explicit mechanism, disputes arise over valuation and timeline. In Tier 2/3 family businesses, death of a partner often triggers succession disputes that can paralyze the business.",
        "Partnership Agreement"))

    return clauses


def main():
    ic = [START_ID]  # mutable counter

    all_clauses = []
    all_clauses.extend(build_rent_agreement_clauses(ic))
    all_clauses.extend(build_sale_of_land_clauses(ic))
    all_clauses.extend(build_partnership_agreement_clauses(ic))

    # ── Validation ──
    rent_count = sum(1 for cl in all_clauses if cl["contract_type"] == "Rent Agreement")
    sale_count = sum(1 for cl in all_clauses if cl["contract_type"] == "Sale of Land/Property")
    partner_count = sum(1 for cl in all_clauses if cl["contract_type"] == "Partnership Agreement")
    total = len(all_clauses)

    # Validate HIGH_RISK_IF_MISSING for jurisdiction + dispute_resolution per contract type
    for ct in ["Rent Agreement", "Sale of Land/Property", "Partnership Agreement"]:
        hr_if_missing_juris_dr = sum(
            1 for cl in all_clauses
            if cl["contract_type"] == ct
            and cl["risk_tier"] == "HIGH_RISK_IF_MISSING"
            and cl["clause_type"] in ("jurisdiction", "dispute_resolution")
        )
        assert hr_if_missing_juris_dr >= 5, (
            f"{ct}: only {hr_if_missing_juris_dr} HIGH_RISK_IF_MISSING "
            f"jurisdiction/dispute_resolution clauses (need >=5)"
        )

    # Validate ID continuity
    ids = [cl["id"] for cl in all_clauses]
    expected_ids = [f"std_{START_ID + i}" for i in range(total)]
    assert ids == expected_ids, "ID sequence gap or overlap detected"

    # Validate required fields
    required = {"id", "text", "clause_type", "risk_tier", "risk_explanation", "contract_type"}
    for cl in all_clauses:
        missing = required - set(cl.keys())
        assert not missing, f"Clause {cl.get('id', '?')} missing fields: {missing}"

    # Write JSON
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_clauses, f, indent=2, ensure_ascii=False)

    # Print summary
    print(f"✅ Generated {total} clauses → {OUTPUT_FILE}")
    print(f"   Rent Agreement:         {rent_count} clauses")
    print(f"   Sale of Land/Property:  {sale_count} clauses")
    print(f"   Partnership Agreement:  {partner_count} clauses")
    print(f"   ID range: std_{START_ID} – std_{START_ID + total - 1}")

    for ct in ["Rent Agreement", "Sale of Land/Property", "Partnership Agreement"]:
        ct_clauses = [cl for cl in all_clauses if cl["contract_type"] == ct]
        by_tier = {}
        for cl in ct_clauses:
            by_tier.setdefault(cl["risk_tier"], 0)
            by_tier[cl["risk_tier"]] += 1
        juris_dr = sum(
            1 for cl in ct_clauses
            if cl["risk_tier"] == "HIGH_RISK_IF_MISSING"
            and cl["clause_type"] in ("jurisdiction", "dispute_resolution")
        )
        print(f"\n   {ct}:")
        for tier in ["STANDARD", "HIGH_RISK", "HIGH_RISK_IF_MISSING"]:
            print(f"     {tier}: {by_tier.get(tier, 0)}")
        print(f"     HIGH_RISK_IF_MISSING (jurisdiction/dispute_resolution): {juris_dr}")


if __name__ == "__main__":
    main()
