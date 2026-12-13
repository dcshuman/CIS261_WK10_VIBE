#Damian Shuman
#CIS261
#WK10 VIBE Coding



"""Student grade calculator and record manager."""

import os
import sys
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path

DATA_FILE = Path(__file__).with_name("student_grades.txt")


@dataclass
class Student:
    name: str
    student_id: str
    test1: float
    test2: float
    test3: float
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        self.average = (self.test1 + self.test2 + self.test3) / 3
        if self.average >= 90:
            self.grade = "A"
        elif self.average >= 80:
            self.grade = "B"
        elif self.average >= 70:
            self.grade = "C"
        elif self.average >= 60:
            self.grade = "D"
        else:
            self.grade = "F"


def load_students(file_path=None):
    """Load valid student records, reporting malformed lines and file errors."""
    if file_path is None:
        file_path = DATA_FILE
    students = []
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipped invalid record on line {line_number}: expected 7 fields.")
                    continue
                try:
                    name, student_id = fields[:2]
                    scores = [float(score) for score in fields[2:5]]
                    if any(
                        not isfinite(score) or score < 0 or score > 100
                        for score in scores
                    ):
                        raise ValueError("test scores must be between 0 and 100")
                    students.append(Student(name, student_id, *scores))
                except ValueError as error:
                    print(f"Skipped invalid record on line {line_number}: {error}.")
    except FileNotFoundError:
        print("No saved records found. Starting with an empty student list.")
    except OSError as error:
        print(f"Could not load student records: {error}")
    except UnicodeError as error:
        print(f"Could not read student records because the file encoding is invalid: {error}")
    return students


def save_students(students, file_path=None):
    """Write all student records in the required pipe-delimited format."""
    if file_path is None:
        file_path = DATA_FILE
    try:
        with open(file_path, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.student_id}|"
                    f"{student.test1:.2f}|{student.test2:.2f}|{student.test3:.2f}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False
    print(f"Saved {len(students)} student record(s) to {file_path}.")
    return True


def prompt_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value or "\n" in value:
            print("The | character cannot be used in a name or ID.")
        else:
            return value


def prompt_score(test_number):
    while True:
        try:
            score = float(input(f"Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a valid number.")
            continue
        if 0 <= score <= 100:
            return score
        print("Test scores must be between 0 and 100.")


def add_student(students):
    print("\nAdd Student")
    name = prompt_text("Student name: ")
    student_id = prompt_text("Student ID: ")
    scores = [prompt_score(test_number) for test_number in range(1, 4)]
    student = Student(name, student_id, *scores)
    students.append(student)
    print(
        f"Added {student.name}: average {student.average:.2f}, "
        f"grade {student.grade}."
    )


def display_students(students):
    if not students:
        print("\nThere are no student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.name,
            student.student_id,
            f"{student.test1:.2f}",
            f"{student.test2:.2f}",
            f"{student.test3:.2f}",
            f"{student.average:.2f}",
            student.grade,
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    print()
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_statistics(students):
    if not students:
        print("\nClass statistics are unavailable because there are no student records.")
        return

    highest = max(students, key=lambda student: student.average)
    lowest = min(students, key=lambda student: student.average)
    class_average = sum(student.average for student in students) / len(students)
    print("\nClass Statistics")
    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")


def search_students(students):
    search_name = input("\nEnter a student name to search for: ").strip()
    if not search_name:
        print("Search name cannot be blank.")
        return
    matches = [
        student for student in students
        if search_name.casefold() in student.name.casefold()
    ]
    if matches:
        print(f"Found {len(matches)} matching student record(s):")
        display_students(matches)
    else:
        print(f"No students found matching '{search_name}'.")


def menu_choice():
    print(
        "\nStudent Grade Calculator\n"
        "1. Add a student\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search students by name\n"
        "5. Save records\n"
        "Press Esc to save and exit"
    )

    if not sys.stdin.isatty():
        return input("Select an option (or type esc to exit): ").strip().casefold()

    print("Select an option: ", end="", flush=True)
    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print()
    return "exit" if key == "\x1b" else key.casefold()


def main():
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")

    try:
        while True:
            choice = menu_choice()
            if choice in ("exit", "esc"):
                break
            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_statistics(students)
            elif choice == "4":
                search_students(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Please choose an option from 1 to 5, or press Esc to exit.")
    except EOFError:
        print("\nInput ended. Saving records before exit.")
    finally:
        save_students(students)

    print("Goodbye!")


if __name__ == "__main__":
    main()
