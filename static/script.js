
// Chọn phương thức phân nhóm
function chooseMethod(method) {

    document.getElementById("method").value = method;

    const gameArea = document.getElementById("gameArea");
    const manualArea = document.getElementById("manualArea");

    if (method === "random") {

        gameArea.style.display = "block";
        manualArea.style.display = "none";

    } else {

        gameArea.style.display = "none";
        manualArea.style.display = "block";

    }
}


// Chọn trò chơi
function chooseGame(game, button) {

    document.getElementById("game").value = game;

    // Bỏ trạng thái chọn ở các trò chơi khác
    document.querySelectorAll(".game-card").forEach(card => {
        card.classList.remove("selected");
    });

    // Đánh dấu trò chơi đang chọn
    button.classList.add("selected");

}


// Kiểm tra trước khi phân nhóm
document.getElementById("assignmentForm").addEventListener(
    "submit",
    function(event) {

        const method = document.getElementById("method").value;

        const game = document.getElementById("game").value;

        if (method === "random" && game === "") {

            event.preventDefault();

            alert("Bạn hãy chọn một trò chơi trước nhé!");

        }

        if (method === "manual") {

            const checked = document.querySelectorAll(
                'input[name="student_ids"]:checked'
            );

            if (checked.length === 0) {

                event.preventDefault();

                alert("Bạn chưa chọn học sinh!");

            }

        }

    }
);
