function validateRegister() {
  const p = document.getElementById("password");
  const c = document.getElementById("confirm_password");
  if (p && c && p.value !== c.value) {
    alert("Passwords do not match.");
    return false;
  }
  return true;
}

document.addEventListener("DOMContentLoaded", () => {
  if (!document.getElementById("taskList")) return;

  let tasks = Array.isArray(window.TASKS) ? window.TASKS : [];
  let editingId = null;

  const taskList = document.getElementById("taskList");
  const emptyState = document.getElementById("emptyState");
  const searchInput = document.getElementById("searchInput");
  const filterSelect = document.getElementById("filterSelect");
  const modal = document.getElementById("taskModal");
  const form = document.getElementById("taskForm");

  function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
      "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"
    }[c]));
  }

  function formatDate(value) {
    if (!value) return "No due date";
    const d = new Date(value + "T00:00:00");
    return d.toLocaleDateString(undefined, {month:"short", day:"numeric", year:"numeric"});
  }

  function render() {
    const q = searchInput.value.toLowerCase().trim();
    const filter = filterSelect.value;

    const filtered = tasks.filter(t => {
      const matchesText = `${t.title} ${t.description || ""}`.toLowerCase().includes(q);
      const matchesFilter =
        filter === "All" ||
        (filter === "High" && t.priority === "High") ||
        t.status === filter;
      return matchesText && matchesFilter;
    });

    document.getElementById("totalCount").textContent = tasks.length;
    document.getElementById("pendingCount").textContent = tasks.filter(t => t.status === "Pending").length;
    document.getElementById("completedCount").textContent = tasks.filter(t => t.status === "Completed").length;
    document.getElementById("highCount").textContent = tasks.filter(t => t.priority === "High").length;

    taskList.innerHTML = filtered.map(t => `
      <article class="task-card ${t.status === "Completed" ? "done" : ""}">
        <button class="task-check ${t.status === "Completed" ? "checked" : ""}" onclick="toggleTask(${t.id})">
          ${t.status === "Completed" ? "✓" : ""}
        </button>
        <div class="task-main">
          <div class="task-title-row">
            <h3>${esc(t.title)}</h3>
            <span class="priority ${String(t.priority).toLowerCase()}">${esc(t.priority)}</span>
          </div>
          <p>${esc(t.description || "No description added.")}</p>
          <div class="task-meta">
            <span>◷ ${formatDate(t.due_date)}</span>
            <span class="status ${String(t.status).toLowerCase()}">${esc(t.status)}</span>
          </div>
        </div>
        <div class="task-actions">
          <button title="Edit" onclick="editTask(${t.id})">✎</button>
          <button title="Delete" class="danger" onclick="deleteTask(${t.id})">⌫</button>
        </div>
      </article>
    `).join("");

    emptyState.classList.toggle("hidden", filtered.length !== 0);
  }

  function openModal(task = null) {
    editingId = task ? task.id : null;
    document.getElementById("modalEyebrow").textContent = task ? "EDIT TASK" : "NEW TASK";
    document.getElementById("modalTitle").textContent = task ? "Edit your task" : "Create a task";
    document.getElementById("saveTaskBtn").innerHTML = task ? "Update Task <span>→</span>" : "Save Task <span>→</span>";
    document.getElementById("taskTitle").value = task?.title || "";
    document.getElementById("taskDescription").value = task?.description || "";
    document.getElementById("taskDueDate").value = task?.due_date || "";
    document.getElementById("taskPriority").value = task?.priority || "Medium";
    document.getElementById("taskStatus").value = task?.status || "Pending";
    modal.classList.remove("hidden");
    setTimeout(() => document.getElementById("taskTitle").focus(), 100);
  }

  function closeModal() {
    modal.classList.add("hidden");
    editingId = null;
    form.reset();
    document.getElementById("taskPriority").value = "Medium";
    document.getElementById("taskStatus").value = "Pending";
  }

  document.getElementById("addTaskBtn").addEventListener("click", () => openModal());
  document.querySelectorAll("[data-close-modal]").forEach(el => el.addEventListener("click", closeModal));
  searchInput.addEventListener("input", render);
  filterSelect.addEventListener("change", render);

  form.addEventListener("submit", async e => {
    e.preventDefault();
    const payload = {
      title: document.getElementById("taskTitle").value.trim(),
      description: document.getElementById("taskDescription").value.trim(),
      due_date: document.getElementById("taskDueDate").value,
      priority: document.getElementById("taskPriority").value,
      status: document.getElementById("taskStatus").value
    };

    const url = editingId ? `/api/tasks/${editingId}` : "/api/tasks";
    const method = editingId ? "PUT" : "POST";

    const res = await fetch(url, {
      method,
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (!res.ok || !data.success) {
      alert(data.message || "Something went wrong.");
      return;
    }
    location.reload();
  });

  window.editTask = id => {
    const task = tasks.find(t => Number(t.id) === Number(id));
    if (task) openModal(task);
  };

  window.deleteTask = async id => {
    if (!confirm("Delete this task permanently?")) return;
    const res = await fetch(`/api/tasks/${id}`, {method:"DELETE"});
    const data = await res.json();
    if (data.success) {
      tasks = tasks.filter(t => Number(t.id) !== Number(id));
      render();
    } else alert(data.message || "Could not delete task.");
  };

  window.toggleTask = async id => {
    const res = await fetch(`/api/tasks/${id}/toggle`, {method:"PATCH"});
    const data = await res.json();
    if (data.success) location.reload();
    else alert(data.message || "Could not update task.");
  };

  document.querySelectorAll("[data-filter-link]").forEach(link => {
    link.addEventListener("click", () => {
      filterSelect.value = link.dataset.filterLink;
      render();
    });
  });

  const menuBtn = document.getElementById("menuBtn");
  const sidebar = document.getElementById("sidebar");
  menuBtn?.addEventListener("click", () => sidebar.classList.toggle("open"));

  render();
});
