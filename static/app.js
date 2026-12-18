let activityCount = Number(localStorage.getItem("activityCount")) || 0;

function updateProgress() {
    document.getElementById("studyCount").textContent = activityCount;

    let percentage = Math.min(activityCount * 10, 100);

    document.getElementById("progressBar").style.width = percentage + "%";

    document.getElementById("progressText").textContent =
        activityCount + " activities completed";

    localStorage.setItem("activityCount", activityCount);
}

async function postData(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Something went wrong.");
    }

    return result;
}

async function askTutor() {
    const question = document.getElementById("question").value;
    const output = document.getElementById("chatResult");

    try {
        const data = await postData("/api/chat", {
            message: question
        });

        output.textContent = data.reply;
        activityCount++;
        updateProgress();

    } catch (error) {
        output.textContent = error.message;
    }
}

async function generateNotes() {
    const text = document.getElementById("notesText").value;
    const output = document.getElementById("notesResult");

    try {
        const data = await postData("/api/notes", { text });

        output.textContent = data.summary;
        activityCount++;
        updateProgress();

    } catch (error) {
        output.textContent = error.message;
    }
}

async function generateQuiz() {
    const topic = document.getElementById("quizTopic").value;
    const output = document.getElementById("quizResult");

    try {
        const data = await postData("/api/quiz", { topic });

        output.innerHTML = "";

        data.questions.forEach((question, index) => {
            const div = document.createElement("div");

            const heading = document.createElement("h3");
            heading.textContent = `${index + 1}. ${question.q}`;
            div.appendChild(heading);

            question.options.forEach((option, optionIndex) => {
                const label = document.createElement("label");
                const radio = document.createElement("input");

                radio.type = "radio";
                radio.name = "question" + index;
                radio.value = optionIndex;
                radio.style.width = "auto";

                label.appendChild(radio);
                label.append(" " + option);
                div.appendChild(label);
                div.appendChild(document.createElement("br"));
            });

            div.dataset.answer = question.answer;
            div.style.marginBottom = "20px";
            output.appendChild(div);
        });

        const button = document.createElement("button");
        button.textContent = "Submit Quiz";
        button.onclick = () => checkQuiz(output);

        output.appendChild(button);

    } catch (error) {
        output.textContent = error.message;
    }
}

function checkQuiz(output) {
    const questions = output.querySelectorAll("[data-answer]");
    let score = 0;

    questions.forEach((question, index) => {
        const selected = output.querySelector(
            `input[name="question${index}"]:checked`
        );

        if (selected && Number(selected.value) === Number(question.dataset.answer)) {
            score++;
        }
    });

    const result = document.createElement("p");
    result.textContent = `Your score: ${score} / ${questions.length}`;

    output.appendChild(result);

    activityCount++;
    updateProgress();
}

async function uploadDocument() {
    const fileInput = document.getElementById("documentFile");
    const output = document.getElementById("uploadResult");

    if (!fileInput.files.length) {
        output.textContent = "Please select a PDF or TXT file.";
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        const response = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Upload failed.");
        }

        output.textContent =
            "File: " + data.filename +
            "\n\nSummary:\n" + data.summary;

        activityCount++;
        updateProgress();

    } catch (error) {
        output.textContent = error.message;
    }
}

updateProgress();