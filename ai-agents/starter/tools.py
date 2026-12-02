"""Front Desk's tools. The docstrings matter: Ollama turns each one into the tool description the model reads."""
import brightside


def find_sessions(subject: str, year: int) -> str:
    """Find timetable sessions for a subject and school year, with free places.

    Args:
        subject: maths, english or science
        year: the student's school year, 3 to 12

    Returns:
        Each matching session: id, day, time, tutor and free places
    """
    found = [s for s in brightside.sessions()
             if s["subject"] == subject.lower().strip() and brightside.in_years(s["years"], int(year))]
    if not found:
        return f"No {subject} sessions for Year {year}."
    return "\n".join(brightside.describe(s) for s in found)


def search_notes(query: str) -> str:
    """Search Brightside Tutoring's notes: prices, policies, subjects, tutors, opening hours, term dates.

    Args:
        query: a few words to search for, like "refund policy"

    Returns:
        The best matching sections, each with its source file
    """
    found = brightside.search(query, k=2)
    if not found:
        return "Nothing in the notes matches that."
    return "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in found)


PRICES = {"small group": 45, "one-on-one": 85, "hsc intensive": 70}  # per lesson, from prices.md


def quote_term(students: int, lesson_type: str) -> str:
    """Work out the price of one 10-week term for one or more brothers and sisters.

    Args:
        students: how many children from the same family
        lesson_type: small group, one-on-one or hsc intensive

    Returns:
        The term price with the working shown
    """
    kind = lesson_type.lower().replace("-", " ").replace("one on one", "one-on-one").strip()
    if kind not in PRICES:
        return f"Unknown lesson type {lesson_type}. Use one of: {', '.join(PRICES)}."
    students = int(students)
    full = PRICES[kind] * 10 * students
    if students < 2:
        return f"{kind}: ${PRICES[kind]} x 10 lessons = ${full} for the term."
    return (f"{kind}: ${PRICES[kind]} x 10 lessons x {students} children = ${full}, "
            f"minus 10% for brothers and sisters = ${full * 0.9:.0f} for the term.")


def book_trial(student: str, year: int, session_id: str) -> str:
    """Book a new student's free trial lesson into one session.

    Args:
        student: the student's first name
        year: the student's school year
        session_id: the session id from find_sessions, like M3

    Returns:
        A confirmation, or why it was not booked
    """
    return brightside.add_booking(student, int(year), session_id)


def check_account(family: str) -> str:
    """Look up a family's invoices and what they still owe.

    Args:
        family: the family name or the parent's name

    Returns:
        Each invoice with amount, paid and due date, and the total owing
    """
    f = brightside.family(family)
    if not f:
        return f"No account found for {family}."
    lines = [f"{f['parent']} ({', '.join(f['students'])})"]
    owing = 0
    for i in f["invoices"]:
        left = i["amount"] - i["paid"]
        owing += left
        status = "paid in full" if left == 0 else f"${left} owing, due {i['due']}"
        lines.append(f"{i['number']} {i['term']}: ${i['amount']}, paid ${i['paid']}, {status}")
    lines.append(f"Total owing: ${owing}")
    return "\n".join(lines)


def remember_fact(family: str, fact: str) -> str:
    """Save a lasting fact about a family for next time, like a preferred day or a child's needs.

    Args:
        family: the family name
        fact: one short fact, like "Leo prefers Saturday mornings"

    Returns:
        Everything now remembered about that family
    """
    facts = brightside.remember(family, fact.strip())
    return f"Remembered for {family}: " + "; ".join(facts)


def forget_fact(family: str, number: int) -> str:
    """Remove a remembered fact that is wrong or out of date. Do this before saving the new fact.

    Args:
        family: the family name
        number: the fact's number in the remembered list, starting at 1

    Returns:
        The facts still remembered, numbered
    """
    facts = brightside.forget(family, int(number))
    return "Still remembered: " + "; ".join(f"{n}. {f}" for n, f in enumerate(facts, 1))
