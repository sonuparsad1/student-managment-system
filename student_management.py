import json
import os
from typing import List, Dict, Any, Optional

DB_FILE = "students_db.json"


# ============ SIMPLE COLOR HELPER (for CLI) ============ #

def color(text: str, code: str) -> str:
    """Add basic ANSI color. Works in most terminals."""
    return f"\033[{code}m{text}\033[0m"


# ============ INPUT HELPER FUNCTIONS ============ #

def input_name(prompt: str) -> str:
    """
    Accept only proper names:
    - Not empty
    - Only letters and spaces
    - Rejects things like '123', 'Rahul123', '4567'
    - Accepts 'Rahul', 'Rahul Kumar', 'A B'
    """
    while True:
        s = input(prompt).strip()
        if not s:
            print(color("Name cannot be empty. Try again.", "91"))
            continue
        # Check all chars are letters or spaces
        if not all(ch.isalpha() or ch.isspace() for ch in s):
            print(color("Name must contain ONLY letters and spaces (no digits or symbols).", "91"))
            continue
        return s


def input_semester(prompt: str) -> str:
    """Semester should be integer 1–12."""
    while True:
        s = input(prompt).strip()
        if not s:
            print(color("Semester cannot be empty.", "91"))
            continue
        try:
            val = int(s)
            if 1 <= val <= 12:
                return str(val)
            else:
                print(color("Semester should be between 1 and 12.", "91"))
        except ValueError:
            print(color("Semester must be a number (e.g., 1, 2, 3).", "91"))


def input_mark(prompt: str, min_val: float = 0.0, max_val: float = 100.0) -> float:
    """Marks input: numeric only, between min_val and max_val."""
    while True:
        s = input(prompt).strip()
        try:
            val = float(s)
            if min_val <= val <= max_val:
                return val
            else:
                print(color(f"Marks must be between {min_val} and {max_val}.", "91"))
        except ValueError:
            print(color("Marks must be a number. Try again.", "91"))


def input_choice(prompt: str, options: List[str]) -> str:
    """Only accept values present in options list (for menus)."""
    options_set = set(options)
    options_str = "/".join(options)
    while True:
        s = input(prompt).strip()
        if s in options_set:
            return s
        print(color(f"Invalid choice. Please enter one of: {options_str}", "91"))


def input_yes_no(prompt: str) -> str:
    """Only accept 'y' or 'n'."""
    while True:
        s = input(prompt).strip().lower()
        if s in ("y", "n"):
            return s
        print(color("Please enter 'y' or 'n' only.", "91"))


def input_custom_subject() -> str:
    """Custom subject name: non-empty, must contain at least one letter."""
    while True:
        s = input("Enter subject name: ").strip()
        if not s:
            print(color("Subject name cannot be empty.", "91"))
            continue
        if not any(ch.isalpha() for ch in s):
            print(color("Subject name must contain letters.", "91"))
            continue
        return s


# ============ DEGREE & SUBJECT OPTIONS ============ #

DEGREE_OPTIONS = [
    "B.Tech CSE",
    "B.Tech ECE",
    "B.Tech EEE",
    "B.Tech Mechanical",
    "B.Tech Civil",
    "B.Tech IT",
    "B.Tech AI & DS",
    "B.Tech Chemical",
]

SUBJECT_OPTIONS = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Programming in C",
    "Python Programming",
    "Data Structures",
    "DBMS",
    "Operating Systems",
]


def input_degree() -> str:
    """Choose degree from predefined engineering options, or enter custom degree."""
    print(color("\nSelect Degree / Course:", "94"))
    for idx, deg in enumerate(DEGREE_OPTIONS, start=1):
        print(f"{idx}. {deg}")
    print(f"{len(DEGREE_OPTIONS) + 1}. Other (enter manually)")

    valid = [str(i) for i in range(1, len(DEGREE_OPTIONS) + 2)]
    choice = input_choice("Your choice: ", valid)

    if choice == str(len(DEGREE_OPTIONS) + 1):
        # Custom degree
        while True:
            d = input("Enter degree/course name: ").strip()
            if not d:
                print(color("Degree cannot be empty.", "91"))
                continue
            return d
    else:
        return DEGREE_OPTIONS[int(choice) - 1]


def select_subject() -> Optional[str]:
    """Show subject list and return selected subject name or None to stop."""
    print(color("\nSelect Subject:", "94"))
    print("0. Finish (stop adding subjects)")
    for idx, sub in enumerate(SUBJECT_OPTIONS, start=1):
        print(f"{idx}. {sub}")
    print(f"{len(SUBJECT_OPTIONS) + 1}. Other (custom subject)")

    valid = ["0"] + [str(i) for i in range(1, len(SUBJECT_OPTIONS) + 2)]
    choice = input_choice("Your choice: ", valid)

    if choice == "0":
        return None
    elif choice == str(len(SUBJECT_OPTIONS) + 1):
        return input_custom_subject()
    else:
        return SUBJECT_OPTIONS[int(choice) - 1]


# ============ STUDENT CLASS ============ #

class Student:
    def __init__(self, sid: str, name: str, course: str, semester: str, marks=None):
        if marks is None:
            marks = {}
        self.id = sid
        self.name = name
        self.course = course
        self.semester = semester
        self.marks: Dict[str, float] = marks
        self.total: float = 0.0
        self.percentage: float = 0.0
        self.grade: str = "N/A"
        self.recalculate_result()

    def recalculate_result(self) -> None:
        """Calculate total, percentage, grade."""
        if not self.marks:
            self.total = 0.0
            self.percentage = 0.0
            self.grade = "N/A"
            return

        self.total = sum(self.marks.values())
        max_total = len(self.marks) * 100

        if max_total == 0:
            self.percentage = 0.0
            self.grade = "N/A"
            return

        self.percentage = round((self.total / max_total) * 100, 2)
        self.grade = self._calculate_grade(self.percentage)

    @staticmethod
    def _calculate_grade(p: float) -> str:
        if p >= 90:
            return "A+"
        elif p >= 80:
            return "A"
        elif p >= 70:
            return "B+"
        elif p >= 60:
            return "B"
        elif p >= 50:
            return "C"
        elif p >= 40:
            return "D"
        else:
            return "F"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "course": self.course,
            "semester": self.semester,
            "marks": self.marks,
            "total": self.total,
            "percentage": self.percentage,
            "grade": self.grade,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Student":
        return Student(
            sid=data.get("id", ""),
            name=data.get("name", ""),
            course=data.get("course", ""),
            semester=data.get("semester", ""),
            marks=data.get("marks", {}),
        )


# ============ MANAGER CLASS ============ #

class StudentManager:
    def __init__(self, db_file: str = DB_FILE):
        self.db_file = db_file
        self.students: List[Student] = []
        self.load()

    # ---------- DB load/save ---------- #
    def load(self) -> None:
        if not os.path.exists(self.db_file):
            self.students = []
            return
        with open(self.db_file, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
        self.students = [Student.from_dict(item) for item in data]

    def save(self) -> None:
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump([s.to_dict() for s in self.students], f, indent=4)

    # ---------- Helpers ---------- #
    def _generate_id(self) -> str:
        """Auto generate ID: S001, S002, ..."""
        ids = [s.id for s in self.students if s.id.startswith("S")]
        nums = []
        for sid in ids:
            try:
                nums.append(int(sid[1:]))
            except ValueError:
                pass
        next_num = max(nums) + 1 if nums else 1
        return f"S{next_num:03d}"

    def find_by_id(self, sid: str) -> Optional[Student]:
        for s in self.students:
            if s.id == sid:
                return s
        return None

    def find_by_name(self, name: str) -> List[Student]:
        name = name.lower()
        return [s for s in self.students if name in s.name.lower()]

    # ---------- Core Operations ---------- #
    def add_student(self) -> None:
        print(color("\n┌── Add New Student ──────────────────────┐", "96"))
        sid = self._generate_id()
        print(color(f"│ Generated Student ID: {sid}", "96"))
        print(color("└──────────────────────────────────────────┘", "96"))

        # Name: only letters + spaces
        name = input_name("Enter Name      : ")

        # Degree from options
        course = input_degree()

        # Semester (1–12)
        semester = input_semester("Enter Semester  : ")

        s = Student(sid=sid, name=name, course=course, semester=semester)
        self.students.append(s)
        self.save()
        print(color("✔ Student basic details saved.", "92"))

        # MCQ style marks question
        print(color("\nDo you want to enter marks now?", "94"))
        print("1. Yes, enter marks now")
        print("2. No, skip marks for now")

        choice = input_choice("Your choice (1/2): ", ["1", "2"])

        if choice == "1":
            self.add_or_update_marks_for_student(s)
            self.save()
        else:
            print(color("Skipping marks entry for now.", "93"))

    def add_or_update_marks(self) -> None:
        print(color("\n┌── Add / Update Marks ───────────────────┐", "96"))
        sid = input("Enter Student ID: ").strip()
        s = self.find_by_id(sid)
        if not s:
            print(color("❌ Student not found.", "91"))
            return
        self.add_or_update_marks_for_student(s)
        self.save()

    def add_or_update_marks_for_student(self, s: Student) -> None:
        print(color(f"\nMarks entry for: {s.name} (ID: {s.id})", "94"))

        while True:
            subject = select_subject()
            if subject is None:
                break
            marks = input_mark(f"Marks in {subject} (0-100): ")
            s.marks[subject] = marks
            print(color(f"✔ {subject} = {marks} saved.\n", "92"))

        s.recalculate_result()
        print(color("✔ Marks & grade updated!", "92"))
        self._print_student(s)

    def view_all(self) -> None:
        print(color("\n╔══════════ STUDENT LIST ══════════╗", "96"))
        if not self.students:
            print(color("No students in database.", "93"))
            print(color("╚═══════════════════════════════════╝", "96"))
            return

        data = sorted(self.students, key=lambda x: x.name.lower())

        print(color(f"Total students: {len(data)}", "90"))
        print(color("╚═══════════════════════════════════╝", "96"))

        for i, s in enumerate(data, start=1):
            print(color(f"\n[{i}] ----------------------------------------", "90"))
            self._print_student(s)

    def _grade_color(self, grade: str) -> str:
        if grade in ("A+", "A", "B+"):
            return "92"  # green
        elif grade in ("B", "C", "D"):
            return "93"  # yellow
        elif grade == "F":
            return "91"  # red
        else:
            return "97"  # white

    def _print_student(self, s: Student) -> None:
        grade_col = self._grade_color(s.grade)

        print(color(f"ID       : {s.id}", "97"))
        print(color(f"Name     : {s.name}", "97"))

        print(color(f"Course   : {s.course}", "97"))
        print(color(f"Semester : {s.semester}", "97"))

        print(color(f"Total    : {s.total}", "96"))
        print(color(f"%        : {s.percentage}", "96"))
        print(color(f"Grade    : ", "96") + color(s.grade, grade_col))

        if s.marks:
            print(color("Marks:", "94"))
            for sub, m in s.marks.items():
                print(f"  • {sub:<20}: {m}")
        else:
            print(color("Marks    : Not added yet.", "93"))

    def search_student(self) -> None:
        print(color("\n┌── Search Student ───────────────────────┐", "96"))
        print("1) By ID")
        print("2) By Name")
        mode = input_choice("Choice (1/2): ", ["1", "2"])

        if mode == "1":
            sid = input("Enter ID: ").strip()
            s = self.find_by_id(sid)
            if not s:
                print(color("❌ No student found with this ID.", "91"))
                return
            self._print_student(s)
        elif mode == "2":
            name = input("Enter name (full/partial): ").strip()
            results = self.find_by_name(name)
            if not results:
                print(color("❌ No matching student found.", "91"))
                return
            for s in results:
                print(color("\n------------------------------------------", "90"))
                self._print_student(s)

    def update_details(self) -> None:
        print(color("\n┌── Update Student Details ───────────────┐", "96"))
        sid = input("Enter Student ID: ").strip()
        s = self.find_by_id(sid)
        if not s:
            print(color("❌ Student not found.", "91"))
            return

        print(f"Current Name     : {s.name}")
        new_name = input("New name (blank = no change): ").strip()
        if new_name:
            if all(ch.isalpha() or ch.isspace() for ch in new_name):
                s.name = new_name
            else:
                print(color("Ignored: name must contain only letters and spaces.", "93"))

        print(f"Current Course   : {s.course}")
        change_course = input_yes_no("Change course? (y/n): ")
        if change_course == "y":
            s.course = input_degree()

        print(f"Current Semester : {s.semester}")
        new_sem = input("New semester (blank = no change): ").strip()
        if new_sem:
            try:
                val = int(new_sem)
                if 1 <= val <= 12:
                    s.semester = str(val)
                else:
                    print(color("Ignored: semester should be between 1 and 12.", "93"))
            except ValueError:
                print(color("Ignored: semester must be a number.", "93"))

        self.save()
        print(color("✔ Details updated successfully!", "92"))

    def delete_student(self) -> None:
        print(color("\n┌── Delete Student ───────────────────────┐", "96"))
        sid = input("Enter Student ID: ").strip()
        s = self.find_by_id(sid)
        if not s:
            print(color("❌ Student not found.", "91"))
            return

        confirm = input_yes_no(f"Are you sure to delete {s.name}? (y/n): ")
        if confirm == "y":
            self.students.remove(s)
            self.save()
            print(color("✔ Student deleted.", "92"))
        else:
            print(color("Deletion cancelled.", "93"))

    def show_toppers(self) -> None:
        print(color("\n┌── Toppers ──────────────────────────────┐", "96"))
        valid = [s for s in self.students if s.marks]
        if not valid:
            print(color("No students with marks.", "93"))
            return

        valid_sorted = sorted(valid, key=lambda x: x.percentage, reverse=True)
        limit_str = input("How many toppers to show? (default 3): ").strip()
        try:
            limit = int(limit_str) if limit_str else 3
        except ValueError:
            limit = 3

        for i, s in enumerate(valid_sorted[:limit], start=1):
            print(color(f"\nRank #{i}", "94"))
            self._print_student(s)


# ============ MAIN MENU ============ #

def main_menu() -> None:
    manager = StudentManager()

    while True:
        print(color("\n════════════════════════════════════════════", "95"))
        print(color("       STUDENT MANAGEMENT SYSTEM", "95"))
        print(color("════════════════════════════════════════════", "95"))
        print("1. Add New Student (with option to add marks)")
        print("2. Add / Update Marks for Existing Student")
        print("3. View All Students")
        print("4. Search Student")
        print("5. Update Student Details")
        print("6. Delete Student")
        print("7. Show Toppers")
        print("8. Exit")

        choice = input_choice(color("Enter your choice (1-8): ", "96"),
                              ["1", "2", "3", "4", "5", "6", "7", "8"])

        if choice == "1":
            manager.add_student()
        elif choice == "2":
            manager.add_or_update_marks()
        elif choice == "3":
            manager.view_all()
        elif choice == "4":
            manager.search_student()
        elif choice == "5":
            manager.update_details()
        elif choice == "6":
            manager.delete_student()
        elif choice == "7":
            manager.show_toppers()
        elif choice == "8":
            print(color("Bye 👋", "92"))
            break


if __name__ == "__main__":
    main_menu()
