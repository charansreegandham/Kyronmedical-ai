window.appState = {
  reason: "",
  matchedDoctor: "",
  specialty: "",
  offeredSlots: [],
  selectedSlot: "",
  chatHistory: []
};

async function send() {
  let msg = document.getElementById("msg").value;
  let chat = document.getElementById("chatbox");

  if (!msg.trim()) return;

  chat.innerHTML += `<div class="user">${msg}</div>`;

  window.appState.chatHistory.push({
    role: "user",
    content: msg
  });

  let res = await fetch("/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ message: msg })
  });

  let data = await res.json();

  chat.innerHTML += `<div class="ai">${data.reply}</div>`;

  window.appState.chatHistory.push({
    role: "assistant",
    content: data.reply
  });

  document.getElementById("msg").value = "";
  chat.scrollTop = chat.scrollHeight;
}

async function bookAppointment(doctor, slot) {
  let fname = document.getElementById("fname").value;
  let lname = document.getElementById("lname").value;
  let dob = document.getElementById("dob").value;
  let phone = document.getElementById("phone").value;
  let email = document.getElementById("email").value;

  if (!fname || !lname || !dob || !phone || !email) {
    alert("Please fill all fields before booking");
    return;
  }

  let data = {
    doctor: doctor,
    slot: slot,
    fname: fname,
    lname: lname,
    dob: dob,
    phone: phone,
    email: email
  };

  let res = await fetch("/book", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(data)
  });

  let result = await res.json();

  let box = document.getElementById("appointment");

  if (result.error) {
    box.innerHTML = `${result.error}`;
    return;
  }

  window.appState.selectedSlot = slot;
  window.appState.matchedDoctor = doctor;

  box.innerHTML = `Appointment booked successfully<br>
Doctor: ${result.doctor}<br>
Slot: ${result.slot}`;
}

async function findDoctor() {
  let problem = document.getElementById("problem").value;

  let res = await fetch("/slots", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ body_part: problem })
  });

  let doctors = await res.json();

  let box = document.getElementById("appointment");
  box.innerHTML = "";

  window.appState.reason = problem;
  window.appState.offeredSlots = [];
  window.appState.matchedDoctor = "";
  window.appState.specialty = "";

  if (doctors.length == 0) {
    box.innerHTML = "No doctors available for this issue";
    return;
  }

  doctors.forEach(doc => {
    box.innerHTML += `<h4>${doc.name}</h4>`;

    if (!window.appState.matchedDoctor) {
      window.appState.matchedDoctor = doc.name;
      window.appState.specialty = doc.specialty || "";
      window.appState.offeredSlots = doc.slots || [];
    }

    doc.slots.forEach(slot => {
      box.innerHTML += `<button onclick="bookAppointment('${doc.name}','${slot}')">${slot}</button>`;
    });

    box.innerHTML += "<hr>";
  });
}

function showOptions(options) {
  let chat = document.getElementById("chatbox");

  options.forEach(opt => {
    chat.innerHTML += `<button onclick="sendOption('${opt}')">${opt}</button>`;
  });
}

function sendOption(option) {
  document.getElementById("msg").value = option;
  send();
}

document.addEventListener("DOMContentLoaded", () => {
  let continueBtn = document.getElementById("continueCallBtn");

  if (continueBtn) {
    continueBtn.addEventListener("click", async () => {
      let fname = document.getElementById("fname").value;
      let lname = document.getElementById("lname").value;
      let dob = document.getElementById("dob").value;
      let phone = document.getElementById("phone").value;
      let email = document.getElementById("email").value;

      if (!fname || !lname || !dob || !phone || !email) {
        alert("Please fill patient details first");
        return;
      }

      let payload = {
        first_name: fname,
        last_name: lname,
        dob: dob,
        phone: phone,
        email: email,
        reason: window.appState.reason,
        matched_doctor: window.appState.matchedDoctor,
        specialty: window.appState.specialty,
        offered_slots: window.appState.offeredSlots,
        chat_history: window.appState.chatHistory
      };

      try {
        let res = await fetch("/start-voice-call", {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(payload)
        });

        let data = await res.json();
        console.log(data);

        if (data.success) {
          alert("Calling your phone now...");
        } else {
          alert("Voice call failed: " + data.message);
        }
      } catch (err) {
        console.error(err);
        alert("Error starting voice call");
      }
    });
  }
});