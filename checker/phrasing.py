"""Constrained drafting vocabulary for sentence fidelity.

License particular words in context, never a free-form tail after a heading,
request, citation or attestation. Source facts remain the only data authority.
"""
import re

from .citations import CHARGES


# Each row adds alternative expressions only when the source contains the cue.
EQUIVALENTS = (
    (r"attend|attendance", "attendance attend"),
    (r"cooperat\w*", "cooperation cooperate"),
    (r"witness\w*", "witness witnesses"),
    (r"(?:influenc|intimidat|interfer|tamper)\w*|avoid contact",
     "interference interfere influencing intimidating avoid refrain"),
    (r"similar offen[cs]es?", "commit refrain avoid"),
    (r"(?:offer|willing|ready)\w*", "offer willing ready"),
    (r"(?:offer|willing|ready)\w*.{0,55}\b(?:bond|surety)", "provide furnish execute"),
    (r"investigat\w*|cooperat\w*", "investigation"),
    (r"disput\w*|den(?:y|ies|ied)", "dispute disputed deny denies"),
    (r"judicial custody", "remanded remand"),
    (r"remain\w* in (?:judicial )?custody", "continuing"),
    (r"pending|pendency", "pending pendency"),
    (r"prior|previous|earlier|before", "prior previous earlier"),
    (r"reject\w*|refusal", "refusal rejection rejected"),
    (r"(?:lived|resided|resides|residence)", "residence"),
    (r"by force", "forcibly"),
    (r"knowing", "knowingly"),
    (r"hearing", "listed"),
    (r"tried|trying", "efforts"),
    (r"record\w*|documents?|copies", "records"),
    (r"charged?|bns", "charge"),
    (r"reject\w*|refusal", "prior"),
    (r"charge sheet|antecedents?", "status"),
    (r"recovery record", "occurred"),
    (r"personal bond", "own"),
    (r"(?:unable|inability).{0,30}surety", "indigence"),
    (r"price|paid|entire|whole|nothing", "full"),
    (r"shortfalls?", "correct leaving arrears"),
    (r"both payslips", "two"),
    (r"replacement", "supply"),
    (r"stopped working", "failure"),
    (r"(?:unavailable|unreadable)", "particular"),
    (r"(?:no|without) filing date", "selected"),
    (r"\b(?:notice|dispatch|delivery)\b", "dispatch"),
    (r"(?:supplied|delivered|payable to)", "favour favor"),
    (r"paid|payments?|receipts?|credit\w*", "paid payments credits credited"),
    (r"deduct\w*|credits?|receipts?", "deductions"),
    (r"invoice|price|fee|agreement", "price"),
    (r"agreement|agreed|signed|order", "agreed"),
    (r"due|overdue|payable", "falls fell due"),
    (r"remain\w*|still|unpaid|outstanding|nothing|no payment|not delivered", "remains outstanding"),
    (r"delivered|supplied", "supplied delivered"),
    (r"allows?|gives?|provides?", "gives allows provides"),
    (r"sent|posted|dispatched", "sent posted dispatched dispatch"),
    (r"notifi\w*|informed|intimation", "informed notified"),
    (r"receiv\w*|receipt", "receiving received"),
    (r"repl\w*|response", "reply replied"),
    (r"holds?|possession", "held possession"),
    (r"retailer|store", "store retailer"),
    (r"mixer|appliance", "appliance"),
    (r"bought|purchased", "purchased bought"),
    (r"follow-up|followed up", "followed up"),
    (r"(?:in )?writing|written", "writing written"),
    (r"response|respond", "respond"),
    (r"cause|technician", "technical"),
    (r"delay|late|interval", "delay"),
    (r"explain\w*|explanation", "explanation"),
    (r"illustrations?|files?|agreement", "performance"),
    (r"business and payments", "conduct responsible"),
)

# Scoped legal and form vocabulary. Do not include arbitrary people, locations,
# occupations, medical terms, transaction identifiers or positive event verbs.
CONTEXT = (
    (r"dear|yours (?:truly|faithfully|sincerely)", "dear yours faithfully sincerely truly"),
    (r"trading as", "write capacity person"),
    (r"salar\w*|payroll|payslips?", "provide make good"),
    (r"\b(?:request|complaint)\b", "resolve ask concerning confined rests"),
    (r"claim", "make claim"),
    (r"hearing|since", "more"),
    (r"attendance", "supports"),
    (r"presume|personal bond|without sureties", "accept ask presume view"),
    (r"detention", "changes reduce need detention"),
    (r"parity", "claim automatic parity"),
    (r"cognizance", "take"),
    (r"proceedings|complaint|remedies", "including requirements yet"),
    (r"filing|limitation", "hold requested outside"),
    (r"establish\w*", "establish establishing established alone depend supported"),
    (r"if .*?\b(?:cause|service)\b", "if sufficient shown excuses default limitation"),
    (r"condonation", "condonation assumed cannot"),
    (r"unsigned|unsworn", "unsigned unsworn deponent"),
    (r"verif\w*|affirm\w*", "verify identifying information knowledge others separately preceding paragraphs propose records checked unresolved affirmation"),
    (r"legal submissions", "submissions advice"),
    (r"\b(?:draft|hold|filing|counsel)\b.{0,24}\breview\b", "draft review hold limitation"),
    (r"before the competent", "competent"),
    (r"\b(?:prayer|request|release|seek|grant|summons|relief)\b", "request appropriate considers release fixed law accordance take proof pending"),
    (r"undertake|undertakings?", "undertake"),
    (r"conditions?", "imposed"),
    (r"fir|bns|complaint", "alone"),
    (r"cases?|convictions?", "apart"),
    (r"(?:first|second) accused", "first second"),
    (r"\bin charge of\b", "charge"),
    (r"(?:invoice|salary|advance|payments?|balance|dues|credits?|price)", "total totalling totaling full wholly balance"),
    (r"records for reference|available records", "reference records available"),
    (r"(?:bank|cheque|memo|tracking)", "states records shows"),
    (r"in (?:my|his|her|their) favou?r", "favour favor"),
    (r"\b(?:recover\w*|remedies)\b", "recover proceedings reserve"),
    (r"notice|demand", "give including requirements"),
    (r"territorial jurisdiction|collection account", "territorial invoked because collection maintains"),
    (r"presumption", "relies rebuttable presumption proof foundational"),
    (r"notice|dispatch|service|payment|accrual|filing|deadline|cause of action|limitation",
     "accrual expiry expired ended runs ordinary calendar window deadline unadjusted last"),
    (r"(?:within|outside|beyond).{0,24}\b(?:month|period)\b", "outside falls"),
    (r"no (?:reply|payment|money)", "followed made"),
    (r"proposed (?:application|filing|dispatch)", "proposed"),
    (r"counsel review", "review"),
)

# These verbs introduce a request or a point to check. With a finite factual
# clause, keep testing the words after the clause boundary as ordinary facts.
DIRECTIVE = re.compile(
    r"^(?:please |kindly |counsel (?:should|must) |only then |before filing, )?"
    r"(?:check|verify|obtain|confirm|assess|preserve|consider|calculate|do not plead)\b", re.I
)
REVIEW = """check verify obtain confirm assess preserve consider calculate plead
details proper parties address falls particulars history postal basis deemed
prior parallel proceedings making non-duplication declaration changed circumstances
matters status previous records only then local supported boundary given
expiry accrual window court holidays applicable exclusions before considering
based sufficient condonation delay dispatch proof evidence email role distinct
co-accused attendance secured yet""".split()


def source_vocabulary(facts):
    lower = facts.casefold()
    allowed = set()
    for pattern, words in EQUIVALENTS:
        if re.search(r"\b(?:" + pattern + r")\b", lower):
            allowed.update(words.split())
    for code in re.findall(r"\bbns\s+(?:section\s+)?(\d+\(\d+\))", lower):
        if code in CHARGES:
            allowed.add(CHARGES[code][2])
            allowed.update({"303(2)": ["theft"], "309(4)": ["robbery"],
                            "318(4)": ["cheating"]}.get(code, []))
    return allowed


def drafting_words(sentence):
    text = sentence.strip().casefold()
    words = set()
    for pattern, extra in CONTEXT:
        if re.search(r"\b(?:" + pattern + r")\b", text):
            words.update(extra.split())
    if DIRECTIVE.match(text) and not re.search(r"\b(?:because|since|given that|due to|as a result)\b", text):
        words.update(REVIEW)
    return words
