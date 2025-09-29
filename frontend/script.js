document.addEventListener("DOMContentLoaded", function() {
    fetchDashboardData();
});

function fetchDashboardData() {
    fetch("http://127.0.0.1:8000/dashboard-data") 
    .then(response => response.json())
    .then(data => {
        document.getElementById("appointments-count").textContent = data.appointments;
        document.getElementById("cleaning-count").textContent = data.cleaning;
        document.getElementById("inventory-count").textContent = data.inventory;
    })
    .catch(error => console.error("Error fetching dashboard data:", error));
}

function sendQuery() {
    let userInput = document.getElementById("user-input").value.trim();
    if (!userInput) return;

    let chatbox = document.getElementById("chatbox");
    chatbox.innerHTML += `<p><strong>You:</strong> ${userInput}</p>`;

    document.getElementById("user-input").value = "";

    fetch("http://127.0.0.1:8000/chatbot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: userInput })
    })
    .then(response => response.json())
    .then(data => {
        chatbox.innerHTML += `<p><strong>Bot:</strong> ${data.response}</p>`;
        chatbox.scrollTop = chatbox.scrollHeight;
    })
    .catch(error => {
        console.error("Error:", error);
        chatbox.innerHTML += `<p><strong>Bot:</strong> Error connecting to server.</p>`;
    });
}
