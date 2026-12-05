
from flask import Flask, render_template, request, redirect, url_for, flash
from openpyxl import load_workbook
from pathlib import Path
import json
import random
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key"
)

# File lưu danh sách học sinh
DATA_FILE = Path(__file__).with_name("students.json")


# Đọc danh sách học sinh
def load_students():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


# Lưu danh sách học sinh
def save_students(students):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(students, file, ensure_ascii=False, indent=4)


# Trang chủ
@app.route("/")
def home():
    return render_template("index.html")


# Trang quản lý học sinh
@app.route("/students")
def students():
    student_list = load_students()

    return render_template(
        "students.html",
        students=student_list
    )


# Thêm học sinh thủ công
@app.route("/add_student", methods=["POST"])
def add_student():

    name = request.form.get("name", "").strip()

    student_list = load_students()

    if not name:
        flash("Vui lòng nhập tên học sinh!")
        return redirect(url_for("students"))

    # Kiểm tra tên trùng
    for student in student_list:
        if student["name"].casefold() == name.casefold():
            flash("Học sinh này đã có trong danh sách!")
            return redirect(url_for("students"))

    new_id = max(
        [student["id"] for student in student_list],
        default=0
    ) + 1

    student_list.append({
        "id": new_id,
        "name": name
    })

    save_students(student_list)

    flash("Đã thêm học sinh thành công!")

    return redirect(url_for("students"))


# Xóa học sinh
@app.route("/delete_student/<int:student_id>", methods=["POST"])
def delete_student(student_id):

    student_list = load_students()

    student_list = [
        student for student in student_list
        if student["id"] != student_id
    ]

    save_students(student_list)

    flash("Đã xóa học sinh!")

    return redirect(url_for("students"))


# Tải danh sách học sinh từ Excel
@app.route("/upload_excel", methods=["POST"])
def upload_excel():

    file = request.files.get("excel_file")

    if not file or file.filename == "":
        flash("Bạn chưa chọn file Excel!")
        return redirect(url_for("students"))

    if not file.filename.lower().endswith(".xlsx"):
        flash("Vui lòng sử dụng file Excel định dạng .xlsx!")
        return redirect(url_for("students"))

    try:
        workbook = load_workbook(
            file.stream,
            read_only=True,
            data_only=True
        )

        sheet = workbook.active

        # Dòng đầu tiên phải là tiêu đề Họ và tên
        header = sheet.cell(row=1, column=1).value

        if str(header).strip().casefold() not in [
            "họ và tên", "ho va ten", "tên học sinh", "ten hoc sinh"
        ]:
            workbook.close()
            flash("Cột đầu tiên cần có tiêu đề Họ và tên!")
            return redirect(url_for("students"))

        student_list = load_students()

        existing_names = {
            student["name"].casefold()
            for student in student_list
        }

        added = 0

        for row in sheet.iter_rows(
            min_row=2,
            min_col=1,
            max_col=1,
            values_only=True
        ):
            value = row[0]

            if value is None:
                continue

            name = str(value).strip()

            if not name:
                continue

            if name.casefold() in existing_names:
                continue

            new_id = max(
                [student["id"] for student in student_list],
                default=0
            ) + 1

            student_list.append({
                "id": new_id,
                "name": name
            })

            existing_names.add(name.casefold())
            added += 1

        workbook.close()

        save_students(student_list)

        flash(f"Đã nhập thành công {added} học sinh từ Excel!")

    except Exception:
        flash("Không thể đọc file Excel. Hãy kiểm tra lại file!")

    return redirect(url_for("students"))



# ==============================
# PHÂN CÔNG TRỰC NHẬT
# ==============================

ASSIGNMENT_FILE = Path(__file__).with_name("assignments.json")


# Lưu kết quả phân nhóm
def save_assignments(data):
    with open(ASSIGNMENT_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# Tạo thứ tự học sinh bằng trò chơi
def play_game(students, game):
    result = students.copy()

    if game in ["lottery", "wheel", "race"]:
        random.shuffle(result)

    elif game == "rps":
        scores = {}

        for student in result:
            score = 0

            for _ in range(3):
                student_choice = random.choice(
                    ["rock", "paper", "scissors"]
                )

                ai_choice = random.choice(
                    ["rock", "paper", "scissors"]
                )

                if student_choice == ai_choice:
                    score += 0.5

                elif (
                    (student_choice == "rock" and ai_choice == "scissors")
                    or
                    (student_choice == "paper" and ai_choice == "rock")
                    or
                    (student_choice == "scissors" and ai_choice == "paper")
                ):
                    score += 1

            scores[student["id"]] = score

        random.shuffle(result)

        result.sort(
            key=lambda student: scores[student["id"]],
            reverse=True
        )

    return result


# Chia danh sách thành các nhóm
def make_groups(students, group_size):
    groups = []

    for i in range(0, len(students), group_size):
        groups.append(students[i:i + group_size])

    return groups


# Trang phân công
@app.route("/assignment")
def assignment():
    student_list = load_students()

    return render_template(
        "assignment.html",
        students=student_list
    )


# Xử lý phân nhóm
@app.route("/create_groups", methods=["POST"])
def create_groups():
    student_list = load_students()

    method = request.form.get("method")
    game = request.form.get("game")
    mode = request.form.get("mode")

    try:
        group_size = int(request.form.get("group_size", 5))
    except ValueError:
        flash("Số học sinh mỗi nhóm không hợp lệ!")
        return redirect(url_for("assignment"))

    if group_size < 1:
        flash("Số học sinh mỗi nhóm phải lớn hơn 0!")
        return redirect(url_for("assignment"))

    if method == "manual":
        selected_ids = set(request.form.getlist("student_ids"))

        selected_students = [
            student for student in student_list
            if str(student["id"]) in selected_ids
        ]

        if len(selected_students) != len(selected_ids):
            flash("Danh sách học sinh không hợp lệ!")
            return redirect(url_for("assignment"))

        if not selected_students:
            flash("Bạn chưa chọn học sinh!")
            return redirect(url_for("assignment"))

        result = selected_students

    elif method == "random":
        if not student_list:
            flash("Chưa có danh sách học sinh!")
            return redirect(url_for("assignment"))

        if game not in ["lottery", "wheel", "race", "rps"]:
            flash("Vui lòng chọn một trò chơi!")
            return redirect(url_for("assignment"))

        result = play_game(student_list, game)

    else:
        flash("Phương thức phân nhóm không hợp lệ!")
        return redirect(url_for("assignment"))

    groups = make_groups(result, group_size)

    data = {
        "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "method": method,
        "game": game if method == "random" else "manual",
        "mode": mode,
        "group_size": group_size,
        "groups": groups
    }

    save_assignments(data)

    return render_template(
        "assignment.html",
        students=student_list,
        groups=groups,
        game=game,
        method=method
    )

if __name__ == "__main__":
    app.run(debug=True)
