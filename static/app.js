const state = { doctors: [], patients: [], appointments: [], prescriptions: [], departments: [] };

const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" }[c]));
const initials = (name) => name.split(" ").map((p) => p[0]).slice(0, 2).join("");

function showToast(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2600);
}

async function api(url, options = {}) {
    const response = await fetch(url, { headers: { "Content-Type": "application/json" }, ...options });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed");
    return data;
}

async function loadAll() {
    state.departments = await api("/api/departments");
    state.doctors = await api("/api/doctors");
    state.patients = await api("/api/patients");
    state.appointments = await api("/api/appointments");
    state.prescriptions = await api("/api/prescriptions");
    renderDepartments();
    renderDoctors();
    renderPatients();
    renderAppointments();
    renderPrescriptions();
}

function renderDepartments() {
    const filter = $("#departmentFilter");
    filter.innerHTML = '<option value="">All departments</option>' + state.departments.map((d) => `<option value="${escapeHtml(d.name)}">${escapeHtml(d.name)}</option>`).join("");
}

function renderDoctors() {
    const preview = state.doctors.slice(0, 4).map((d) => `
        <div class="doctor-row">
            <div class="doctor-avatar">${initials(d.name)}</div>
            <div><strong>${escapeHtml(d.name)}</strong><small>${escapeHtml(d.department)} · ${escapeHtml(d.room)}</small></div>
            <span class="available-dot">● Available</span>
        </div>`).join("");
    $("#doctorPreview").innerHTML = preview;

    $("#doctorGrid").innerHTML = state.doctors.map((d) => `
        <article class="doctor-card">
            <div class="doctor-avatar">${initials(d.name)}</div>
            <h3>${escapeHtml(d.name)}</h3>
            <p>${escapeHtml(d.specialty)}</p>
            <p>${escapeHtml(d.department)} · ${escapeHtml(d.room)}</p>
            <div class="card-footer"><small>${escapeHtml(d.schedule)}</small><span class="available-dot">● Available</span></div>
        </article>`).join("");
}

function renderPatients() {
    $("#patientTable").innerHTML = state.patients.map((p) => `
        <tr><td><strong>${escapeHtml(p.name)}</strong></td><td>${escapeHtml(p.phone)}</td><td>${escapeHtml(p.email || "—")}</td><td>${escapeHtml(p.date_of_birth || "—")}</td></tr>`).join("");
}

function statusClass(status) { return `status-${status.toLowerCase()}`; }

function renderAppointments() {
    const sorted = [...state.appointments].sort((a, b) => `${a.appointment_date}${a.appointment_time}`.localeCompare(`${b.appointment_date}${b.appointment_time}`));
    $("#recentAppointments").innerHTML = sorted.slice(0, 5).map((a) => `
        <div class="appointment-row">
            <div class="time-box">${escapeHtml(a.appointment_time)}</div>
            <div><strong>${escapeHtml(a.patient)}</strong><small>${escapeHtml(a.doctor)} · ${escapeHtml(a.department)}</small></div>
            <span class="status ${statusClass(a.status)}">${escapeHtml(a.status)}</span>
        </div>`).join("");

    $("#appointmentTable").innerHTML = sorted.map((a) => `
        <tr>
            <td><strong>${escapeHtml(a.patient)}</strong></td>
            <td>${escapeHtml(a.doctor)}</td>
            <td>${escapeHtml(a.appointment_date)} · ${escapeHtml(a.appointment_time)}</td>
            <td><span class="status ${statusClass(a.status)}">${escapeHtml(a.status)}</span></td>
            <td><button class="action-button" data-confirm="${a.id}" ${a.status === "Cancelled" ? "disabled" : ""}>Confirm</button> <button class="action-button" data-cancel="${a.id}">Cancel</button></td>
        </tr>`).join("");
}

function renderPrescriptions() {
    $("#prescriptionGrid").innerHTML = state.prescriptions.length ? state.prescriptions.map((p) => `
        <article class="prescription-card"><p>MEDICATION RECORD</p><h3>${escapeHtml(p.patient)}</h3><p><strong>Diagnosis:</strong> ${escapeHtml(p.diagnosis)}</p><p><strong>Medicines:</strong> ${escapeHtml(p.medicines)}</p><p>${escapeHtml(p.instructions || "No special instructions")}</p></article>`).join("") : '<p style="padding:18px;color:#7a8699">No prescriptions yet.</p>';
}

function openModal(title, body) {
    $("#modalContent").innerHTML = `<h2>${title}</h2>${body}`;
    $("#modal").classList.add("open");
    $("#modal").setAttribute("aria-hidden", "false");
}
function closeModal() { $("#modal").classList.remove("open"); $("#modal").setAttribute("aria-hidden", "true"); }

function appointmentForm() {
    openModal("Book an appointment", `
        <form id="appointmentForm" class="form-grid">
            <label class="full">Patient<select name="patient_id" required><option value="">Select patient</option>${state.patients.map((p) => `<option value="${p.id}">${escapeHtml(p.name)}</option>`).join("")}</select></label>
            <label class="full">Doctor<select name="doctor_id" required><option value="">Select doctor</option>${state.doctors.map((d) => `<option value="${d.id}">${escapeHtml(d.name)} — ${escapeHtml(d.department)}</option>`).join("")}</select></label>
            <label>Date<input type="date" name="appointment_date" required></label>
            <label>Time<input type="time" name="appointment_time" required></label>
            <label class="full">Reason<textarea name="reason" placeholder="Brief reason for visit"></textarea></label>
            <div class="form-actions full"><button class="primary-button" type="submit">Book Appointment</button></div>
        </form>`);
    const today = new Date().toISOString().slice(0, 10);
    $("[name=appointment_date]").value = today;
    $("[name=appointment_date]").min = today;
    $("#appointmentForm").addEventListener("submit", async (event) => {
        event.preventDefault();
        const payload = Object.fromEntries(new FormData(event.currentTarget));
        try {
            await api("/api/appointments", { method: "POST", body: JSON.stringify(payload) });
            closeModal(); showToast("Appointment booked successfully"); await loadAll();
        } catch (error) { showToast(error.message); }
    });
}

function patientForm() {
    openModal("Register a patient", `
        <form id="patientForm" class="form-grid">
            <label class="full">Full name<input name="name" required></label>
            <label>Phone<input name="phone" required></label>
            <label>Email<input type="email" name="email"></label>
            <label class="full">Date of birth<input type="date" name="date_of_birth"></label>
            <div class="form-actions full"><button class="primary-button" type="submit">Register Patient</button></div>
        </form>`);
    $("#patientForm").addEventListener("submit", async (event) => {
        event.preventDefault();
        try {
            await api("/api/patients", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))) });
            closeModal(); showToast("Patient registered"); await loadAll();
        } catch (error) { showToast(error.message); }
    });
}

function prescriptionForm() {
    openModal("Add prescription", `
        <form id="prescriptionForm" class="form-grid">
            <label class="full">Patient<select name="patient_id" required>${state.patients.map((p) => `<option value="${p.id}">${escapeHtml(p.name)}</option>`).join("")}</select></label>
            <label class="full">Diagnosis<input name="diagnosis" required></label>
            <label class="full">Medicines<textarea name="medicines" required></textarea></label>
            <label class="full">Instructions<textarea name="instructions"></textarea></label>
            <div class="form-actions full"><button class="primary-button" type="submit">Save Prescription</button></div>
        </form>`);
    $("#prescriptionForm").addEventListener("submit", async (event) => {
        event.preventDefault();
        try {
            await api("/api/prescriptions", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))) });
            closeModal(); showToast("Prescription saved"); await loadAll();
        } catch (error) { showToast(error.message); }
    });
}

document.querySelectorAll(".nav-item").forEach((button) => button.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    document.querySelectorAll(".view").forEach((view) => view.classList.remove("active"));
    $(`#${button.dataset.view}View`).classList.add("active");
}));
document.querySelectorAll("[data-view-link]").forEach((button) => button.addEventListener("click", () => $(`.nav-item[data-view="${button.dataset.viewLink}"]`).click()));
document.querySelectorAll("[data-action]").forEach((button) => button.addEventListener("click", () => {
    if (button.dataset.action === "new-appointment") appointmentForm();
    if (button.dataset.action === "new-patient") patientForm();
    if (button.dataset.action === "new-prescription") prescriptionForm();
}));
$("#modalClose").addEventListener("click", closeModal);
$("#modal").addEventListener("click", (event) => { if (event.target === $("#modal")) closeModal(); });
$("#departmentFilter").addEventListener("change", async (event) => {
    state.doctors = await api(event.target.value ? `/api/doctors?department=${encodeURIComponent(event.target.value)}` : "/api/doctors");
    renderDoctors();
});
$("#patientSearch").addEventListener("input", async (event) => {
    state.patients = await api(event.target.value ? `/api/patients?search=${encodeURIComponent(event.target.value)}` : "/api/patients");
    renderPatients();
});
document.addEventListener("click", async (event) => {
    if (event.target.dataset.confirm) {
        await api(`/api/appointments/${event.target.dataset.confirm}`, { method: "PATCH", body: JSON.stringify({ status: "Confirmed" }) });
        showToast("Appointment confirmed"); await loadAll();
    }
    if (event.target.dataset.cancel) {
        await api(`/api/appointments/${event.target.dataset.cancel}`, { method: "DELETE" });
        showToast("Appointment cancelled"); await loadAll();
    }
});

loadAll();
