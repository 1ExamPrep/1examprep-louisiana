"""Louisiana facts, license classes and title rules for passyourlouisianacontractorexam.com.

Facts checked December 12, 2026 against:
  LSLBC types of licenses           https://lslbc.louisiana.gov/types-of-licenses
  LSLBC exams and classifications   https://lslbc.louisiana.gov/exams-classifications/
  LSLBC what happens after I apply  https://lslbc.louisiana.gov/what-happens-after-i-apply/
  LSLBC PSI testing notice          https://lslbc.gov/psi-testing-notice/
  LSLBC initial license checklist   https://lslbc.gov/checklist-of-items-required-for-initial-license-and-to-maintain-license/
  La. R.S. 37:2156.1 (net worth)    https://legis.la.gov/legis/LawPrint.aspx?d=165455
  LSLBC candidate bulletins (pre-PSI): Building Construction rev. 10.7.22, Residential rev. 8.10.22,
  Electrical Work (Statewide) rev. 11.6.2023. PSI now publishes the current bulletins.
  City of New Orleans Safety and Permits, Class A and Class D electrical licenses (nola.gov).
Re-check before running ads; bulletins change.
"""
import re

LSLBC = "https://lslbc.louisiana.gov/"
LSLBC_TYPES = "https://lslbc.louisiana.gov/types-of-licenses"
LSLBC_CLASSES = "https://lslbc.louisiana.gov/exams-classifications/"
LSLBC_AFTER = "https://lslbc.louisiana.gov/what-happens-after-i-apply/"
LSLBC_PSI = "https://lslbc.gov/psi-testing-notice/"
LSLBC_CHECKLIST = "https://lslbc.gov/checklist-of-items-required-for-initial-license-and-to-maintain-license/"
RS_2156 = "https://legis.la.gov/legis/LawPrint.aspx?d=165455"
PSI_LA = "https://test-takers.psiexams.com/lacon/test"
NOLA_A = "https://nola.gov/class-a-electrical-license/"
NOLA_D = "https://nola.gov/class-d-journeyman-electrical-license/"
ICC_NOLA = "https://www.iccsafe.org/wp-content/uploads/CO_LA-NewOrleans.pdf"
SPBLA = "https://legis.la.gov/Legis/Law.aspx?d=93223"
NASCLA = "https://www.nascla.org/"
UPDATED = "2026-12-12"
UPDATED_TEXT = "December 12, 2026"

# group -> (label, cover colour, text colour, accent)
GROUPS = {
    "start":       ("Business and Law", "#1f3a5f", "#f4f1ea", "#e9c46a"),
    "major":       ("Commercial major classifications", "#b5462e", "#f4f1ea", "#f2b134"),
    "sub":         ("Commercial subclassifications", "#5f7334", "#f4f1ea", "#e9c46a"),
    "specialty":   ("Commercial specialty classifications", "#2f6f6a", "#f4f1ea", "#e9c46a"),
    "residential": ("Residential licenses", "#e98a5c", "#141414", "#141414"),
    "nascla":      ("NASCLA exams Louisiana accepts", "#3b2f63", "#f4f1ea", "#f2b134"),
    "electrician": ("Electrician licenses (local)", "#f2b134", "#141414", "#141414"),
    "nola":        ("New Orleans stationary engineers", "#232326", "#f2b134", "#f2b134"),
    "plumbing":    ("Plumbing and gas", "#cfe3ea", "#10324a", "#1f3a5f"),
    "codes":       ("Code courses and ICC exams", "#e8d9c4", "#141414", "#1f3a5f"),
    "setup":       ("Licensing and business setup", "#ecebe6", "#141414", "#b5462e"),
}
GROUP_ORDER = list(GROUPS)

LSLBC_TEST = "PSI trade exam plus Business and Law"
# slug: name, group, code, license type, how it is tested, one-line scope, extra facts list
C = {}
def add(slug, name, group, code, lic, test, scope, facts=None, short=None):
    C[slug] = dict(slug=slug, name=name, group=group, code=code, lic=lic, test=test, scope=scope,
                   facts=facts or [], short=short or name)

add("business-and-law", "Louisiana Business and Law", "start", "All LSLBC licenses", "Every license type",
    "Online in the LSLBC Contractor Licensing Portal",
    "the course and 50-question test every LSLBC qualifying party completes once, covering licensing law, contracts, liens, insurance, taxes and project management",
    [("Questions", "50"), ("Time", "About 30 to 45 minutes"), ("Passing score", "70"), ("Where", "LSLBC Contractor Licensing Portal"),
     ("Who takes it", "Each qualifying party, once")], short="Business and Law")
add("building-construction", "Building Construction", "major", "1", "Commercial", LSLBC_TEST,
    "commercial buildings of $50,000 or more; it is the major classification most general contractors hold. It does not cover residential homes, which need a separate residential license",
    [("Questions", "115 multiple choice"), ("Book policy", "Open book"), ("Passing score", "70"), ("NASCLA", "Accepted in place of the trade exam")])
add("highway-street-bridge", "Highway, Street and Bridge Construction", "major", "2", "Commercial", LSLBC_TEST,
    "roads, streets and bridges, with subclassifications for culverts, earthwork and levees, and paving", short="Highway, Street and Bridge")
add("heavy-construction", "Heavy Construction", "major", "3", "Commercial", LSLBC_TEST,
    "heavy civil work such as dredging, transmission lines, foundations and pile driving, industrial pipe, oil field construction, railroads and wharves")
add("municipal-public-works", "Municipal and Public Works Construction", "major", "4", "Commercial", LSLBC_TEST,
    "municipal and public works projects, including water line pipe work", short="Municipal and Public Works")
add("electrical-statewide", "Electrical Work (Statewide)", "major", "5", "Commercial", "PSI trade exam (or NASCLA) plus Business and Law",
    "electrical contracting on commercial jobs over $10,000. It is the state electrical contractor license; individual journeyman and master licenses come from parishes and cities",
    [("Questions", "80 multiple choice"), ("Book policy", "Open book"), ("Time", "4 hours"), ("Passing score", "70"), ("NASCLA", "Accepted for Electrical")],
    short="Electrical Statewide")
add("mechanical-work", "Mechanical Work (Statewide)", "major", "6", "Commercial", LSLBC_TEST,
    "mechanical systems on commercial jobs over $10,000, including HVAC, refrigeration and industrial pipe work", short="Mechanical Work")
add("hvac-refrigeration", "Heat, Air Conditioning, Ventilation, Duct Work and Refrigeration", "sub", "6.1", "Commercial", LSLBC_TEST,
    "HVAC, duct work and refrigeration under the Mechanical classification", short="HVAC and Refrigeration")
add("flooring-decking", "Flooring and Decking", "sub", "1.3", "Commercial", LSLBC_TEST, "commercial flooring and decking under Building Construction")
add("insulation-cold-storage", "Insulation for Cold Storage and Buildings", "sub", "1.5", "Commercial", LSLBC_TEST,
    "insulation for cold storage rooms and buildings under Building Construction", short="Insulation for Cold Storage")
add("lathing-plastering-stucco", "Lathing, Plastering and Stuccoing", "sub", "1.6", "Commercial", LSLBC_TEST,
    "lath, plaster and stucco systems under Building Construction", short="Lathing, Plastering, Stucco")
add("masonry", "Masonry, Brick and Stone", "sub", "1.7", "Commercial", LSLBC_TEST, "masonry, brick and stone under Building Construction", short="Masonry, Brick, Stone")
add("pile-driving", "Pile Driving", "sub", "1.8", "Commercial", LSLBC_TEST, "pile driving under Building Construction")
add("roofing-sheet-metal-siding", "Roofing, Sheet Metal and Siding", "sub", "1.11", "Commercial", LSLBC_TEST,
    "commercial roofing, sheet metal and siding under Building Construction", short="Roofing, Sheet Metal, Siding")
add("steel-erection", "Steel Erection and Installation", "sub", "1.12", "Commercial", LSLBC_TEST, "structural steel erection under Building Construction", short="Steel Erection")
add("swimming-pools", "Swimming Pools", "sub", "1.13", "Commercial", LSLBC_TEST, "commercial swimming pools under Building Construction")
add("culverts-drainage", "Culverts and Drainage Structures", "sub", "2.1", "Commercial", LSLBC_TEST,
    "culverts and drainage structures under Highway, Street and Bridge", short="Culverts and Drainage")
add("earthwork-drainage-levees", "Earthwork, Drainage and Levees", "sub", "2.2", "Commercial", LSLBC_TEST,
    "earthwork, drainage and levee construction under Highway, Street and Bridge", short="Earthwork, Drainage, Levees")
add("electrical-transmission-lines", "Electrical Transmission Lines", "sub", "3.2", "Commercial", LSLBC_TEST,
    "electrical transmission lines under Heavy Construction and Electrical", short="Transmission Lines")
add("foundations-pile-driving", "Foundations and Pile Driving", "sub", "3.3", "Commercial", LSLBC_TEST,
    "foundations and pile driving under Heavy Construction", short="Foundations and Pile Driving")
add("railroads", "Railroads", "sub", "3.6", "Commercial", LSLBC_TEST, "railroad construction under Heavy Construction")
add("pipe-work-water-lines", "Pipe Work (Water Lines)", "sub", "4.1", "Commercial", LSLBC_TEST,
    "water line pipe work under Municipal and Public Works", short="Pipe Work, Water Lines")
add("electrical-controls-instrumentation", "Electrical Controls, Instrumentation and Calibration", "sub", "5.1", "Commercial", LSLBC_TEST,
    "controls, instrumentation and calibration under Electrical", short="Controls and Instrumentation")
add("elevators-escalators-conveyors", "Elevators, Escalators and Conveyors", "sub", "Specialty", "Commercial", LSLBC_TEST,
    "elevators, escalators and conveyor systems", short="Elevators and Conveyors")
add("carpentry", "Carpentry", "specialty", "S.2", "Commercial", LSLBC_TEST, "rough and finish carpentry and millwork")
add("concrete-construction", "Concrete Construction (Excluding Highways, Streets and Bridges)", "specialty", "S.4", "Commercial", LSLBC_TEST,
    "concrete work other than highways, streets and bridges", short="Concrete Construction")
add("curb-gutter-driveways", "Curb, Gutter, Driveways, Sidewalks, Retaining Walls, Patios, Foundations", "specialty", "S.6", "Commercial", LSLBC_TEST,
    "flatwork, curbs, gutters, driveways, retaining walls, patios and foundations", short="Curb, Gutter, Driveways")
add("horizontal-directional-drilling", "Horizontal Directional Drilling", "specialty", "S.8", "Commercial", LSLBC_TEST,
    "horizontal directional drilling for utilities and pipe", short="Directional Drilling")
add("insulation", "Insulation", "specialty", "S.10", "Commercial", LSLBC_TEST, "insulation work outside cold storage")
add("residential-swimming-pools", "Residential Swimming Pools", "specialty", "S.18", "Residential and commercial", LSLBC_TEST,
    "pools at homes; a residential builder must use a sub with this classification on pools over $7,500 if it does not hold it", short="Residential Pools")
add("residential-construction", "Residential Construction", "residential", "9", "Residential", LSLBC_TEST,
    "homes and duplexes over $50,000 and home improvement over $50,000",
    [("Questions", "80 multiple choice"), ("Book policy", "Closed book"), ("Time", "4 hours"), ("Passing score", "70"),
     ("Skip it if", "You already passed Building Construction"), ("NASCLA", "Accepted for Residential")], short="Residential Construction")
add("residential-roofing", "Residential Roofing", "residential", "9.2", "Residential", LSLBC_TEST, "roofing on homes and duplexes")
add("residential-foundations", "Residential Foundations", "residential", "Residential", "Residential", LSLBC_TEST, "foundations for homes and duplexes")
add("nascla-commercial-general-building", "NASCLA Commercial General Building", "nascla", "NASCLA", "Commercial (Building Construction)",
    "NASCLA exam at PSI, plus Louisiana Business and Law", "the national commercial building exam that Louisiana accepts for Building Construction",
    [("Accepted for", "Building Construction, Residential, Electrical"), ("Also needed", "Louisiana Business and Law")], short="NASCLA General Building")
add("nascla-electrical", "NASCLA Electrical Contractor", "nascla", "NASCLA", "Commercial (Electrical)", "NASCLA exam, plus Louisiana Business and Law",
    "NASCLA electrical exams; Louisiana accepts a NASCLA score for the Electrical classification", short="NASCLA Electrical")
add("journeyman-electrician", "Journeyman Electrician", "electrician", "Local", "Parish or city", "Local exam set by your parish or city",
    "journeyman electrician exams. Louisiana has no statewide journeyman license; parishes and cities license electricians")
add("master-electrician", "Master Electrician", "electrician", "Local", "Parish or city", "Local exam set by your parish or city",
    "master electrician exams. Louisiana has no statewide master license; parishes and cities license electricians")
add("new-orleans-journeyman-electrician", "New Orleans Journeyman Electrician (Class D)", "electrician", "ICC G17-N, T17-N, R17", "City of New Orleans",
    "ICC exam, license from New Orleans Safety and Permits", "the City of New Orleans Class D journeyman license, tested by ICC",
    [("Exams", "ICC G17-N, T17-N or R17"), ("Passing score", "70"), ("Issued by", "New Orleans Department of Safety and Permits")], short="New Orleans Journeyman")
add("new-orleans-master-electrician", "New Orleans Master Electrician (Class A)", "electrician", "ICC G16-N, T16-N, R16", "City of New Orleans",
    "ICC exam, license from New Orleans Safety and Permits", "the City of New Orleans master electrician exams, tested by ICC",
    [("Exams", "ICC G16-N, T16-N or R16"), ("Issued by", "New Orleans Department of Safety and Permits")], short="New Orleans Master")
add("nola-stationary-air-conditioning", "New Orleans Stationary Air Conditioning", "nola", "ICC 636, 640, 645-LA", "City of New Orleans", "ICC exam",
    "first, second and third class stationary air conditioning engineer exams for New Orleans", short="Stationary Air Conditioning")
add("nola-stationary-refrigeration", "New Orleans Stationary Refrigeration", "nola", "ICC 635, 639-LA", "City of New Orleans", "ICC exam",
    "first and second class stationary refrigeration engineer exams for New Orleans", short="Stationary Refrigeration")
add("nola-stationary-boilers", "New Orleans Stationary Boilers", "nola", "ICC 632, 641, 661-LA", "City of New Orleans", "ICC exam",
    "first, second and third class stationary boiler engineer exams", short="Stationary Boilers")
add("nola-steam-turbine-engines", "New Orleans Steam Turbine and Internal Combustion Engines", "nola", "ICC 633, 634, 637-LA", "City of New Orleans", "ICC exam",
    "first and second class steam turbine and first class internal combustion engine exams", short="Steam Turbine and IC Engines")
add("master-plumber-gas-fitter", "Master Plumber and Master Gas Fitter Business and Law", "plumbing", "State Plumbing Board", "Louisiana State Plumbing Board",
    "State Plumbing Board exams", "the business and law guide written for Louisiana master plumbers and master natural gas fitters", short="Master Plumber and Gas Fitter")
add("icc-plumbing-gas", "ICC Plumbing and Gas Fitter Exams", "plumbing", "ICC", "Local and national", "ICC exam",
    "ICC national standard plumber, plumber with gas and gas pipe fitter exams", short="ICC Plumbing and Gas")
add("icc-building-contractor", "ICC Building Contractor Exams (A, B, C)", "codes", "ICC F11-13, G11-13", "Local and national", "ICC exam",
    "ICC national standard general, building and residential contractor exams", short="ICC Building Contractor")
add("icc-mechanical", "ICC Master Mechanical", "codes", "ICC F29, G29", "Local and national", "ICC exam",
    "the ICC national standard master mechanical exam, used for New Orleans mechanical licensing", short="ICC Master Mechanical")
add("code-enforcement-officer", "Code Enforcement Officer (ICC CE-O)", "codes", "ICC CE-O", "Code officials", "ICC exam",
    "the ICC code enforcement officer certification", short="Code Enforcement Officer")
add("code-courses", "Code Courses and Safety", "codes", "Courses", "Study aids", "Self study",
    "code review courses, the NEC webinar series and the OSHA 1926 practice exam", short="Code Courses")
add("licensing-business-setup", "Licensing and Business Setup", "setup", "Services", "All license types", "Service",
    "application processing, LLC or corporation filing and the all-in-one business setup packages", short="Business Setup")

CLASS_RULES = [  # order matters: first match wins
    (r"1 package", None),  # resolved by the class named inside
    (r"application processing|license application service|corporation or llc", "licensing-business-setup"),
    (r"master plumber|master plumbers|natural gas", "master-plumber-gas-fitter"),
    (r"nascla commercial general building", "nascla-commercial-general-building"),
    (r"nascla (master|journeyman|residential).*electric|nascla master unlimited", "nascla-electrical"),
    (r"nascla|business and law", "business-and-law"),
    (r"new orleans.*(g17|t17|r17)|journeyman electrician \(icc - (g17|t17|r17)", "new-orleans-journeyman-electrician"),
    (r"new orleans.*(g16|t16|r16)", "new-orleans-master-electrician"),
    (r"stationary air conditioning", "nola-stationary-air-conditioning"),
    (r"stationary refrigeration", "nola-stationary-refrigeration"),
    (r"stationary boilers", "nola-stationary-boilers"),
    (r"steam turbine|internal combustion", "nola-steam-turbine-engines"),
    (r"code enforcement", "code-enforcement-officer"),
    (r"icc [fg](24|25|27|28|33|34)\b|plumbing code", "icc-plumbing-gas"),
    (r"icc [fg]1[123]\b", "icc-building-contractor"),
    (r"icc [fg]29\b", "icc-mechanical"),
    (r"master electrician|icc g16", "master-electrician"),
    (r"journeyman|icc [fg]1[78]\b", "journeyman-electrician"),
    (r"electrical controls", "electrical-controls-instrumentation"),
    (r"transmission lines", "electrical-transmission-lines"),
    (r"electrical statewide", "electrical-statewide"),
    (r"heat, air conditioning", "hvac-refrigeration"),
    (r"mechanical work", "mechanical-work"),
    (r"residential swimming", "residential-swimming-pools"),
    (r"swimming pools", "swimming-pools"),
    (r"residential roofing", "residential-roofing"),
    (r"residential foundations", "residential-foundations"),
    (r"residential", "residential-construction"),
    (r"roofing, sheet metal", "roofing-sheet-metal-siding"),
    (r"foundations and pile driving", "foundations-pile-driving"),
    (r"pile driving", "pile-driving"),
    (r"curb, gutter", "curb-gutter-driveways"),
    (r"concrete construction", "concrete-construction"),
    (r"culverts", "culverts-drainage"),
    (r"earthwork", "earthwork-drainage-levees"),
    (r"flooring", "flooring-decking"),
    (r"horizontal directional", "horizontal-directional-drilling"),
    (r"insulation for cold", "insulation-cold-storage"),
    (r"insulation", "insulation"),
    (r"lathing", "lathing-plastering-stucco"),
    (r"masonry", "masonry"),
    (r"carpentry", "carpentry"),
    (r"steel erection", "steel-erection"),
    (r"elevators", "elevators-escalators-conveyors"),
    (r"railroads", "railroads"),
    (r"pipe work", "pipe-work-water-lines"),
    (r"municipal and public", "municipal-public-works"),
    (r"highway, street", "highway-street-bridge"),
    (r"heavy construction", "heavy-construction"),
    (r"building construction|general building construction", "building-construction"),
    (r"international building code", "building-construction"),
    (r"electrician|electrical code|nec\b", "journeyman-electrician"),
    (r".", "code-courses"),
]


def classify(title):
    t = title.lower()
    if t.startswith("the 1 package"):
        t = t.replace("the 1 package: all-inclusive", "")
    for rx, c in CLASS_RULES[1:]:
        if re.search(rx, t):
            if c == "journeyman-electrician" and re.search(r"webinar|osha", t):
                return "code-courses"
            return c
    return "code-courses"


# package type: key, label, order, what it is, delivery
TYPES = [
    ("service", r"application service|application processing|filing registration", "Licensing service", 10, "a done-for-you licensing or business service", "email"),
    ("questions", r"practice questions|practice exam", "Online practice questions", 7, "an online bank of practice questions", "email"),
    ("one", r"^the 1 package", "The 1 Package", 0, "an all-in-one package: exam prep plus the license application and business setup", "ship"),
    ("ultimate", r"ultimate", "Ultimate package", 1, "the most complete set of books, tabs and courses", "ship"),
    ("rental", r"rental", "Books and courses rental", 2, "a rental of the reference books plus online prep", "ship"),
    ("live", r"live virtual", "Live virtual + self study", 3, "live virtual classes with self-study material", "email"),
    ("tabbed", r"highlighted|with tabs|tabs bundle|\+ tabs", "Highlighted and tabbed books", 4, "a set of the references with highlighting and tabs already applied", "ship"),
    ("books", r"book package|book set|books? package|study guides|code book|study package|exam prep package|jump start|complete .*package|guide to business", "Book package", 5, "a package of the reference books the exam lists", "ship"),
    ("course", r"online exam prep|online course|online prep|exam prep course|webinar|licensing tests", "Online exam prep course", 6, "an online course with lessons and timed practice tests", "email"),
    ("cards", r"flash card", "Flash cards and cram sheet", 8, "a set of flash cards with a one-page cram sheet", "ship"),
    ("guide", r"study guide", "Study guide", 9, "a printed study guide with practice exams", "ship"),
]


def ptype(title):
    t = title.lower()
    if re.search(r"exam prep and study guide", t) and "flash card" not in t:
        return "guide", "Study guide", 9, "a printed study guide with 12 practice exams and 2 final exams", "ship"
    if re.search(r"exam prep and study guide \+ flash card", t):
        return "cards", "Study guide and flash cards", 8, "the study guide plus flash cards", "ship"
    for key, rx, label, order, what, dl in TYPES:
        if re.search(rx, t):
            return key, label, order, what, dl
    return "other", "Exam prep", 11, "exam preparation material", "ship"


def code_year(title):
    m = re.search(r"\b(20\d\d)\b", title)
    return int(m.group(1)) if m else None
