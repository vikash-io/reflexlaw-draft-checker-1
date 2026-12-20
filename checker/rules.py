"""Evidence patterns. Each column separated by | within a regex is an alternative.
Tuples define scope and required signals. Callables return applicability and evidence.
"""

from .clauses import jurisdiction_signals, nonpayment_signals, notice_signals
from .sections import undertaking_signals
from . import body, scope, particulars
from .statutory import company_signals, compensation_signals, prosecutor_hearing

PAY = r"payment|outstanding|recover|invoice|principal|repay"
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
    **body.RULES,
    "LN-GEN-001": particulars.notice_parties,
    "LN-GEN-003": (None, r"demand|call(?:ed)? upon|require you|hereby request"),
    "LN-GEN-005": (None, r"failing|otherwise|legal action|proceedings|suit will follow"),
    "LN-GEN-006": (
        r"demand|called upon",
        r"within\s+[\w() -]+(?:days?|months?|weeks?|hours?)|no later than|on or before|on expiry",
    ),
    "LN-GEN-008": (AFF, AFF, r"deponent|verified|solemnly|affirm"),
    "LN-GEN-009": (r"limitation|time.barred", r"limitation|time.barred", r"\d{4}"),
    "LN-FMT-001": (
        None,
        r"\bref(?:erence)?\b",
        r"post|courier|email|delivery|dispatch",
    ),
    "LN-FMT-002": (None, r"within\s+[\w() -]+(?:days?|months?|weeks?|hours?)|no later than|on or before|upon receipt|on expiry"),
    "LN-FMT-003": (None, r"notice", r"subject|^re\s*:"),
    "LN-CPC-001": (GOV, r"cause of action", r"address|resident", r"relief|demand"),
    "LN-CPC-002": (GOV, r"(?:two|2)\s+months?"),
    "LN-CPC-003": (r"urgent relief|immediate relief", r"leave|permission"),
    "LN-PAY-002": (
        PAY,
        r"principal",
        r"\bpaid\b|payments? received|part[ -]payments?|credits?",
        r"outstanding|balance",
    ),
    "LN-PAY-003": scope.monetary_interest,
    "LN-PAY-004": scope.repayment,
    "LN-SERVICE-001": (r"post|courier|dispatch", r"tracking|receipt|acknowledg|proof"),
    "LN-CTX-001": (r"tenan|lease", r"vacate|terminat", r"days|months"),
    "LN-CTX-002": scope.operational_notice,
    "LN-CTX-003": (r"MSME|micro enterprise|small enterprise", r"due date", r"interest"),
    "LN-CTX-004": (r"arbitrat", r"refer|invoke|appoint", r"dispute"),
    "S138-001": (None, r"complainant", r"accused", r"payee|holder in due course"),
    "S138-002": particulars.cheque_particulars,
    "S138-005": notice_signals,
    "S138-006": nonpayment_signals,
    "S138-008": jurisdiction_signals,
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
    "S138-013": company_signals,
    "S138-014": compensation_signals,
    "S138-015": (r"cognizan|on oath|223\b", r"oath|affidavit|exempt"),
    "S138-016": scope.synopsis,
    "S138-017": (AFF, r"affidavit", r"facts|documents|true"),
    "S138-018": scope.contacts,
    "S138-019": (None, COURT, r"complaint", r"complainant", r"accused"),
    "S138-020": (None, PRAYER, r"summon|punish|convict|try\b|compensation"),
    "S138-021": (None, *EXEC),
    "S138-022": (AFF, AFF, r"true|knowledge|affirm|deponent"),
    "BAIL-001": particulars.fir_details,
    "BAIL-005": (
        None,
        r"grounds|innocent|false implication|parity|flight risk|cooperat|no recovery",
    ),
    "BAIL-006": prosecutor_hearing,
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
    "BAIL-010": undertaking_signals,
    "BAIL-011": (r"bond amount|bond of", r"reasonable|excessive|means|afford"),
    "BAIL-014": (None, particulars.CLASSIFICATION.pattern),
    "BAIL-015": (
        r"death|life imprisonment|repeat convict",
        r"exception|reasonable grounds|infirm|woman|child",
    ),
    "BAIL-016": (r"CrPC|202[0-4]|531\b", CODE, r"pending|savings|531|commencement"),
    "BAIL-017": scope.special_hearing,
    "BAIL-018": lambda text: scope.special_hearing(text, attendance=True),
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
