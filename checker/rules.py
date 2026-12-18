"""Evidence patterns. Each column separated by | within a regex is an alternative.
Each tuple contains a scope cue (None for general rules) and required signals.
"""

PAY = r"payment|outstanding|recover|invoice|principal|repay"
NI = r"cheque|negotiable instruments|\b138\b"
GOV = r"government|public officer|section 80\b"
AFF = r"affidavit|verif(?:y|ication)|sworn"
CODE = r"BNSS|Bharatiya Nagarik|Cr\.?\s*P\.?\s*C|code of criminal procedure"
EXEC = (
    r"\bplace\b|dated at|signed at",
    r"\bdate[d]?\b",
    r"signed|signature|advocate|counsel|sd/-",
)
COURT = r"\bcourt\b|magistrate|sessions judge"
PRAYER = r"\bpray(?:er|s|ed)?\b|relief sought"
RULES = {
    "LN-GEN-001": (
        None,
        r"\bfrom\b|sender|client",
        r"^\s*(?:to|recipient|addressee)\b",
    ),
    "LN-GEN-002": (None, r"facts|background|agreement|transaction|invoice|dated|on \d"),
    "LN-GEN-003": (None, r"demand|call(?:ed)? upon|require you|hereby request"),
    "LN-GEN-004": (None, r"section|under|liable|breach|legal basis|pursuant"),
    "LN-GEN-005": (None, r"consequence|failing|otherwise|legal action|proceedings"),
    "LN-GEN-006": (
        r"demand|called upon",
        r"within\s+[\w() -]+(?:days?|months?|weeks?|hours?)",
    ),
    "LN-GEN-007": (None, EXEC[1], EXEC[2], r"post|courier|email|delivery|dispatch"),
    "LN-GEN-008": (AFF, AFF, r"deponent|verified|solemnly|affirm"),
    "LN-GEN-009": (r"limitation|time.barred", r"limitation|time.barred", r"\d{4}"),
    "LN-FMT-001": (
        None,
        r"\bref(?:erence)?\b",
        r"post|courier|email|delivery|dispatch",
    ),
    "LN-FMT-002": (None, r"within\s+\w+|no later than|on or before"),
    "LN-FMT-003": (None, r"notice", r"subject|^re\s*:"),
    "LN-CPC-001": (GOV, r"cause of action", r"address|resident", r"relief|demand"),
    "LN-CPC-002": (GOV, r"(?:two|2)\s+months?"),
    "LN-CPC-003": (r"urgent relief|immediate relief", r"leave|permission"),
    "LN-PAY-001": (
        PAY,
        r"loan|invoice|transaction|contract|agreement|supply",
        r"₹|INR|Rs\.?|rupees",
    ),
    "LN-PAY-002": (
        PAY,
        r"principal",
        r"paid|payments? received",
        r"outstanding|balance",
    ),
    "LN-PAY-003": (
        r"interest|damages",
        r"contract|agreement|clause|section",
        r"since|from|period",
    ),
    "LN-PAY-004": (
        PAY,
        r"transfer|account|cheque|draft|UPI",
        r"failing|otherwise|action|proceedings",
    ),
    "LN-NI-001": (NI, r"cheque", r"demand|pay\b", r"(15|fifteen)\s+days"),
    "LN-SERVICE-001": (r"post|courier|dispatch", r"tracking|receipt|acknowledg|proof"),
    "LN-CTX-001": (r"tenan|lease", r"vacate|terminat", r"days|months"),
    "LN-CTX-002": (
        r"operational creditor|corporate debtor",
        r"form\s*[34]",
        r"default",
    ),
    "LN-CTX-003": (r"MSME|micro enterprise|small enterprise", r"due date", r"interest"),
    "LN-CTX-004": (r"arbitrat", r"refer|invoke|appoint", r"dispute"),
    "S138-001": (None, r"complainant", r"accused", r"payee|holder in due course"),
    "S138-002": (
        None,
        r"cheque\s*(?:bearing\s+)?(?:no\.?|number|#)?\s*[: -]*\d+",
        r"bank",
        r"₹|INR|Rs\.?|rupees",
    ),
    "S138-003": (None, r"debt|liability|loan|dues", r"enforceable|discharge|repayment"),
    "S138-004": (None, r"present(?:ed|ation)|deposited", r"cheque"),
    "S138-005": (None, r"notice", r"demand|payment", r"sent|dispatch|issued"),
    "S138-006": (
        None,
        r"failed to pay|non.payment|not paid|no payment",
        r"(?:15|fifteen)\s+days",
    ),
    "S138-007": (
        None,
        r"limitation|filed|filing|condon",
        r"cause of action|one month|condon",
    ),
    "S138-008": (None, r"jurisdiction", r"branch|account"),
    "S138-009": (
        r"memo|return slip",
        r"memo|return slip",
        r"bank",
        r"dishonour|unpaid|returned|funds insufficient|insufficient funds",
    ),
    "S138-010": (r"affidavit.*evidence|evidence.*affidavit", r"affidavit", r"145"),
    "S138-011": (
        None,
        r"insufficient funds|funds insufficient|exceeds? arrangement|balance insufficient",
    ),
    "S138-012": (r"cheque", r"cheque", r"presented|presentation|deposit"),
    "S138-013": (
        r"company|pvt|ltd|limited|\bfirm\b",
        r"director|in charge|responsible|partner",
        r"company|firm|limited|ltd",
    ),
    "S138-014": (
        r"interim compensation|143A",
        r"interim compensation",
        r"\d+\s*%|per cent",
    ),
    "S138-015": (r"cognizan|on oath|223\b", r"oath|affidavit|exempt"),
    "S138-016": (r"complaint|138", r"synopsis", r"cause of action", r"relief|prayer"),
    "S138-017": (AFF, r"affidavit", r"facts|documents|true"),
    "S138-018": (r"complaint|138", r"email|e-mail|mobile|whatsapp", r"affidavit"),
    "S138-019": (None, COURT, r"complaint", r"complainant", r"accused"),
    "S138-020": (None, PRAYER, r"summon|punish|convict|try\b|compensation"),
    "S138-021": (None, *EXEC),
    "S138-022": (AFF, AFF, r"true|knowledge|affirm|deponent"),
    "BAIL-001": (
        None,
        COURT,
        r"F\.?I\.?R",
        r"police station|P\.?S\.?\b",
        r"section|u/s",
    ),
    "BAIL-002": (None, r"applicant|petitioner", r"custody|detained|jail", r"arrest"),
    "BAIL-003": (None, CODE, r"\b(?:478|480|483|436|437|439)\b"),
    "BAIL-004": (None, r"alleg|prosecution|accusation", r"applicant|petitioner|role"),
    "BAIL-005": (
        None,
        r"grounds|innocent|false implication|parity|flight risk|cooperat|no recovery",
    ),
    "BAIL-006": (
        r"death|life imprisonment|seven years|7 years",
        r"prosecutor",
        r"hear|opportunity",
    ),
    "BAIL-007": (
        r"exclusively triable|life imprisonment",
        r"prosecutor",
        r"notice|impracticable",
    ),
    "BAIL-008": (
        None,
        r"custody|detention|remand",
        r"since|days|months|years|custody date",
    ),
    "BAIL-009": (
        None,
        r"antecedent|criminal history|prior conviction|no criminal record",
    ),
    "BAIL-010": (
        r"480\s*\(3\)|undertak|seven years|7 years",
        r"attend|appear",
        r"tamper|influenc|threat",
        r"similar offence|repeat",
    ),
    "BAIL-011": (r"bond amount|bond of", r"reasonable|excessive|means|afford"),
    "BAIL-012": (
        r"bond|surety|sureties",
        r"furnish|execute|provide",
        r"bond|sureties|surety",
    ),
    "BAIL-013": (
        None,
        r"(prior|previous|first|earlier|no other).{0,25}bail|bail.{0,20}reject",
    ),
    "BAIL-014": (None, r"\bbailable\b"),
    "BAIL-015": (
        r"death|life imprisonment|repeat convict",
        r"exception|reasonable grounds|infirm|woman|child",
    ),
    "BAIL-016": (r"CrPC|202[0-4]|531\b", CODE, r"pending|savings|531|commencement"),
    "BAIL-017": (r"\b65\b|70\s*\(2\)", r"prosecutor", r"notice"),
    "BAIL-018": (
        r"\b65\b|70\s*\(2\)",
        r"informant|authori[sz]ed person",
        r"present|presence",
    ),
    "BAIL-019": (
        r"undertrial|maximum term|479\b",
        r"half|third|fraction",
        r"detention|custody",
    ),
    "BAIL-020": (r"(?<!non-)(?<!non )\bbailable\b", r"478|436\b", r"release|entitled"),
    "BAIL-021": (
        None,
        COURT,
        r"applicant|petitioner",
        r"state|respondent",
        r"bail application|application for.*bail",
    ),
    "BAIL-022": (None, PRAYER, r"grant|release|enlarge"),
    "BAIL-023": (None, *EXEC),
    "BAIL-024": (AFF, AFF, r"deponent|knowledge|affirm|true"),
}
