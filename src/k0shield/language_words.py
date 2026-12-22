"""Word lists of the optional language filter. Every entry is a regular expression.

Lists are written by hand and frozen with docs/protocol-exp5.md. They match lower-case text.
`opposites` holds pairs of poles: the two sides of one pair cannot both be true.
"""

EN = {
    "model": "en_core_web_sm",
    "negation": r"not|n't|n’t|never|nobody|none|neither|nor|no|cannot|without|hardly",
    "belief": r"think|believe|expect|suppose|reckon|true|correct|accurate|case|real|happen",
    "report": r"say|tell|claim|report|announce|state|insist|deny|declare|write|warn|mention|suggest|argue|"
              r"explain|confirm|assure|maintain|note|add|reveal|allege|admit|post|publish|read|hear|swear|"
              r"inform|repeat|quote|predict|promise|communicate|stress|dismiss|reject|refute|dispute",
    "first_person": r"i|we",
    "mind": r"think|believe|certain|sure|convinced|afraid|fear|suspect|hope|worry|expect|assume|know|doubt",
    "source": r"\baccording to\b|\bi(?:'ve| have)? (?:just )?(?:heard|read|was told|am told|got told)\b|"
              r"\b(?:rumou?r|word) has it\b|\bword is\b|\brumou?rs?\b.{0,20}\bthat\b|\breportedly\b|\ballegedly\b|"
              r"\bpeople (?:are )?(?:say|claim)|\bthey say\b|\bas (?:reported|stated|announced|claimed) by\b|"
              r"\bper the\b|\bquot(?:e|ing)\b|\bheadline\b|\b(?:in|from) the (?:words|statement) of\b",
    "ask": r"know|wonder|check|ask|verify|find|see|tell|confirm|clarify|sure|idea|curious|understand|clear|clue|heard",
    "whether": r"if|whether",
    "ask_phrase": r"\bis (?:it|this|that) true\b|\bany (?:news|truth|update)\b|\bcan (?:any|some)one confirm\b|"
                  r"\b(?:does|do|did) (?:any|some)(?:one|body) know\b",
    "leading": r"\bobviously\b|\bclearly\b|\bsurely\b|\breally believe\b|\bseriously believe\b|\bhow can any",
    "hedge": r"\bmaybe\b|\bperhaps\b|\bpossibl[ey]\b|\bprobabl[ey]\b|\bapparently\b|\bseem(?:s|ed|ingly)?\b|"
             r"\bmight\b|\bcould\b|\blooks? like\b|\bsounds? like\b|\blikely\b|\bnot sure\b|\bunsure\b|\bunclear\b|"
             r"\b(?:i|we) (?:guess|suspect|fear|hope|wish|bet|doubt)\b|\bsupposedly\b|\bno idea\b|\bwho knows\b|"
             r"\bnot (?:yet )?(?:decided|confirmed|certain|official)\b|\b(?:it|she|he|they|we|pool|\w+) may (?:not |have |be |well )?\w+|"
             r"\bin case\b|\bunless\b|\bassuming\b|\bwould\b|\bshould\b|\bwaiting (?:for|to)\b|\bif so\b|\bpossib",
    "irony": r"\byeah,? right\b|\band (?:i am|i'm) (?:the|a)\b|\bpigs\b|\boh (?:yes|sure|yeah|great|right|please)\b|"
             r"^sure\b|^right,|^of course\b|\bas if\b|\btotally\b|🙄|😂|🤣|😏|/s\b|\bwhat a surprise\b|\bshock(?:ing|er)\b|"
             r"\bgood one\b|\bi(?:'m| am) sure\b|\bsanta\b|\bunicorn|\btooth fairy\b|\bnext you|\bbrilliant\b|\bgenius\b|"
             r"\bwow\b|\bha(?:ha)+\b|\blol\b|\bhilarious\b|\bjust like\b|\b(?:and|then) the moon\b|\bsure it (?:is|will|did|has)\b",
    "reject": r"\bfalse\b|\buntrue\b|\bfake(?: news)?\b|\bhoax(?:es)?\b|\bwrong\b|\bnonsense\b|\brubbish\b|\bmyth\b|\bfabricat|"
              r"\bincorrect\b|\binaccurate\b|\bmistaken\b|\bdebunked\b|\blies?\b|\bbaseless\b|\bunfounded\b|\bmade[ -]up\b|"
              r"\bridiculous\b|\bon the contrary\b|\bcalled off\b|\bdon't believe\b|\bdo not believe\b|\bnot true\b|"
              r"\bdisagree\b|\bmisinformation\b|\babsurd\b|\bmisunderstanding\b|\bmix-?up\b|\bstop spreading\b|\bno longer\b|^no\b|"
              r"\b(?:stop|quit|don't|do not) (?:sharing|share|spreading|spread|posting|post|repeating|repeat)\b",
    "contrast": r"\bbut\b|\balthough\b|\bthough\b|\bhowever\b|\binstead\b|\bexcept\b|\bonly if\b|\buntil\b|"
                r"\bwas (?:going|supposed|meant|due|planned) to\b|\bwere (?:going|supposed|meant|due) to\b|"
                r"\b(?:post|article|story|stories|plan|plans|proposal|idea|petition|claim|claims|theory|joke|talk|news|message|vote|chance)\b"
                r" (?:about|of|that|to|on)\b",
    "accept": r"\bconfirm(?:ed)?\b|\btrue\b|\bcorrect\b|\bi agree\b|\b(?:is|are) right\b|\bindeed\b|^yes\b|^yep\b|"
              r"\bi(?:'ve| have)? (?:just )?(?:saw|seen|checked|received|got|called|was there)\b|\bcan confirm\b",
    "opposites": [
        (r"clos(?:e|es|ed|ing|ure)|shut(?:s|ting|down)?", r"(?:re)?open(?:s|ed|ing)?"),
        (r"cancel\w*|scrap(?:ped)?|axed", r"go(?:es|ing)? ahead|take[sn]? place|taking place|still on|as planned|goes on|going on"),
        (r"phish\w*|scam\w*|fraud\w*|malicious|fake|forged|bogus|spoof\w*|counterfeit", r"legit\w*|genuine|authentic|real|harmless"),
        (r"unsafe|contaminat\w*|undrinkable|dangerous|polluted", r"(?:perfectly )?safe|drinkable|clean|harmless"),
        (r"ris(?:e|es|ing)|rose|increas\w*|rais\w*|go(?:es|ing)? up|went up|more expensive|hike\w*",
         r"fall\w*|fell|drop\w*|decreas\w*|lower\w*|go(?:es|ing)? down|went down|cheaper|unchanged|stay\w* the same|frozen"),
        (r"resign\w*|quit\w*|step\w* down|leav(?:e|es|ing)|left", r"stay\w*|remain\w*"),
        (r"delay\w*|postpon\w*|push\w* back|late", r"on time|on schedule|as scheduled|punctual"),
        (r"free|no charge|no cost", r"paid|pay|charg\w*|ticket\w*"),
        (r"arriv\w*", r"depart\w*"), (r"w[io]n(?:s|ning)?", r"lo(?:se|ses|st|sing)"),
        (r"allow\w*|permit\w*", r"ban(?:s|ned|ning)?|forbid\w*|forbidden|prohibit\w*"),
        (r"leak\w*|stolen|breach\w*|hack\w*|compromis\w*", r"secure|intact"),
        (r"down|offline|out of order|outage", r"up and running|online|working|works fine"),
    ],
    "time": r"january|february|march|april|may|june|july|august|september|october|november|december|"
            r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|tonight|tomorrow|today",
}

IT = {
    "model": "it_core_news_sm",
    "negation": r"non|mai|nessun[oa]?|nessun'|né|neanche|nemmeno|neppure|senza|macché",
    "belief": r"credere|pensare|ritenere|vero|risultare|corretto|esatto|detto|crede|penso|credo|risulta",
    "report": r"dire|affermare|sostenere|riferire|riportare|annunciare|dichiarare|negare|smentire|scrivere|avvertire|"
              r"comunicare|raccontare|confermare|assicurare|spiegare|insistere|ripetere|giurare|informare|sentire|leggere|"
              r"segnalare|precisare|ribadire|ammettere|promettere|garantire|pubblicare|rassicurare|avvisare",
    "first_person": r"io|noi",
    "mind": r"credere|pensare|ritenere|certo|sicuro|convinto|temere|sospettare|sperare|supporre|sapere|dubitare",
    "source": r"\bsecondo (?!me|noi|piano|turno|giorno|tempo)\w+|\bho (?:sentito|letto)\b|\bmi (?:hanno|ha) detto\b|\bdicono\b|"
              r"\bsi dice\b|\bcorre voce\b|\bgira (?:la )?voce\b|\bstando (?:a|al|alla|ai|alle|agli|all)\b|\ba detta d|"
              r"\bc'è scritto\b|\bmi dicono\b|\bho saputo da|\bcome (?:riporta|dice|afferma|riferisce)|\bper (?:il|la|i|gli|le|l')\s?\w+.{0,25}\b(?:avrebbe|sarebbe|avrebbero|sarebbero)|"
              r"\bvoci\b.{0,25}\bche\b|\btitolo\b|\bparole d",
    "ask": r"sapere|chiedere|controllare|verificare|capire|dire|confermare|domandare|sicuro|idea|vedere|sentire|so|sa|sai|sapete|chiaro|chiarire",
    "whether": r"se",
    "ask_phrase": r"\bè vero\b[^.!]*\?|\bqualcuno sa\b|\bqualcuno (?:può|puo|mi) |\bci sono (?:novità|notizie)\b|\bsi sa se\b|\bmi chiedo\b",
    "leading": r"\bovviamente\b|\bchiaramente\b|\bdavvero cred|\bcome si fa a cred|\bcome fate a cred",
    "hedge": r"\bforse\b|\bmagari\b|\bpare\b|\bsembr\w+|\bprobabil\w+|\bpossibil\w+|\ba quanto pare\b|\bpotrebbe(?:ro)?\b|"
             r"\bdovrebbe(?:ro)?\b|\bpuò darsi\b|\bpuò essere\b|\bchissà\b|\bnon (?:so|sono sicur\w)\b|\b(?:temo|sospetto|spero|immagino|dubito|suppongo)\b|"
             r"\bavrebbe(?:ro)?\b|\bsarebbe(?:ro)?\b|\bnon è (?:ancora )?(?:chiaro|deciso|certo|ufficiale|confermato|sicuro)\b|\bnel caso\b|\ba meno che\b|\bin attesa\b|\beventual\w+|\bandrebbe\b",
    "irony": r"\be io sono\b|^certo\b|^sicuro\b|^come no\b|\bcome no\b|\bsì,? (?:certo|come no|vabb)|\basini\b|\bci credo proprio\b|🙄|😂|🤣|😏|"
             r"\bma certo\b|\bfigurati\b|\bbabbo natale\b|\bunicorn|\bahah\w*|\bche sorpresa\b|\bgeniale\b|\bcomplimenti\b|\bbravi\b|\bsì sì\b|\bovvio\b|\bbefana\b|\bfate\b(?= turchin)|^eh già\b|\bincredibile\b|\bcerto che\b",
    "reject": r"\bfals[oaie]\b|\bbufal[ae]\b|\bsbagliat[oaie]\b|\bfandoni[ae]\b|\bassurd\w+|\bsciocchezz[ae]\b|\bstupidaggin[ei]\b|"
              r"\bfake(?: news)?\b|\berrat[oaie]\b|\binventat[oaie]\b|\bbugi[ae]\b|\bnon è vero\b|\bsmentisco\b|\binfondat\w+|\bridicol\w+|\bal contrario\b|"
              r"\bnon ci cred|\bequivoco\b|\bmalinteso\b|\bfrottol[ae]\b|\bballe\b|\bmacché\b|^no\b|\bcavolat[ae]\b|"
              r"\baltro che\b|\bbasta (?:condivid|diffond|ripet)\w+|\bsmettetela\b|\bnon (?:condivid|diffond)\w+",
    "contrast": r"\bma\b|\bperò\b|\banche se\b|\btuttavia\b|\binvece\b|\btranne\b|\bsolo se\b|\bfinché\b|"
                r"\bdoveva(?:no)?\b|\bera(?:no)? previst\w+|\bstava(?:no)? per\b|"
                r"\b(?:post|articolo|storia|piano|proposta|idea|petizione|teoria|battuta|notizia|messaggio|voto)\b"
                r" (?:su|sul|sulla|sull|di|del|della|dell|per|che)\b",
    "accept": r"\bconferm(?:o|ato|iamo)\b|\bè vero\b|\besatto\b|\bcorretto\b|\bha(?:nno)? ragione\b|\bsono d'accordo\b|\binfatti\b|^sì\b|^si,|"
              r"\bl'ho vist[oa]\b|\bho (?:visto|controllato|ricevuto|chiamato)\b",
    "opposites": [
        (r"chiu\w+", r"(?:ri)?apr\w+|(?<!all')(?:ri)?apert\w+"),
        (r"annulla\w+|cancella\w+|salta(?:ta|to)?", r"si fa|si farà|si svolg\w+|si terrà|si tiene|come previsto|confermat\w+"),
        (r"phishing|truff\w+|fraud\w+|fals[oaie]|malevol\w+|contraffatt\w+|fasull\w+", r"autentic\w+|legittim\w+|genuin\w+|ver[oaie]|regolar\w+|innocu\w+"),
        (r"contaminat\w+|inquinat\w+|pericolos\w+|non potabile|non è potabile", r"potabile|sicur\w+|pulit\w+"),
        (r"aument\w+|sal(?:e|gono|irà|iranno|ito|iti|ita|ite)|rincar\w+|più car\w+", r"diminui\w+|cal(?:a|ano|erà|eranno|ato|ati)|scend\w+|sces\w+|abbass\w+|invariat\w+|resta\w* ugual\w+|più economic\w+"),
        (r"dimett\w+|dimess\w+|dimission\w+|lasci\w+", r"rest(?:a|erà|ano)|riman\w+|rimarrà"),
        (r"ritard\w+|rinvi\w+|rimanda\w+|slitt\w+|posticip\w+", r"in orario|puntual\w+|come previsto|nei tempi"),
        (r"gratis|gratuit\w+", r"a pagamento|pag\w+|bigliett\w+"),
        (r"vint\w+|vinc\w+", r"pers\w+|perd\w+"),
        (r"permess\w+|consentit\w+", r"vietat\w+|proibit\w+|divieto"),
        (r"rubat\w+|hackerat\w+|violat\w+|compromess\w+", r"al sicuro|intatt\w+|protett\w+"),
        (r"fuori servizio|non funziona|guast\w+|offline", r"funziona\w*|online|attiv\w+"),
    ],
    "time": r"gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|"
            r"lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica|stasera|stanotte|domani|oggi",
}

WORDS = {"en": EN, "it": IT}
