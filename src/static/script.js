// Input elements
const noteTitleInput = document.getElementById('note-title-input');
const noteDescInput = document.getElementById('note-desc-input');
const addNoteBtn = document.getElementById('add-note-btn');
const notesList = document.getElementById('notes-list');

// Modals
const addNoteModalElement = document.getElementById('addNoteModal');
const viewNoteModalElement = document.getElementById('viewNoteModal');
const editNoteModalElement = document.getElementById('editNoteModal');
const deleteConfirmModalElement = document.getElementById('deleteConfirmModal');

let addNoteModal, viewNoteModal, editNoteModal, deleteConfirmModal;

// Modal UI components
const viewNoteTitle = document.getElementById('viewNoteTitle');
const viewNoteDescription = document.getElementById('viewNoteDescription');
const viewNoteDate = document.getElementById('viewNoteDate');
const editNoteIdInput = document.getElementById('edit-note-id');
const editNoteTitleInput = document.getElementById('edit-note-title');
const editNoteDescriptionInput = document.getElementById('edit-note-description');
const saveEditBtn = document.getElementById('save-edit-btn');
const deleteNoteIdInput = document.getElementById('delete-note-id');
const confirmDeleteBtn = document.getElementById('confirm-delete-btn');

const loader = document.getElementById('loader');

/**
 * Format timestamp to readable string
 */
function formatNoteDate(timestamp) {
  if (!timestamp) return '';
  try {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch (e) {
    console.error('Date formatting error:', e);
    return 'Invalid Date';
  }
}

function showLoader() {
  loader.classList.remove('d-none');
}

function hideLoader() {
  loader.classList.add('d-none');
}

/**
 * API: Fetch all notes
 */
async function getNotes() {
  try {
    showLoader();
    const response = await fetch('/api/v1/notes');
    if (!response.ok) throw new Error('Failed to fetch notes');
    const data = await response.json();
    return data.notes;
  } catch (error) {
    console.error('Error fetching notes:', error);
    return [];
  } finally {
    hideLoader();
  }
}

/**
 * Creates the "+" card that triggers the add modal
 */
function createPlusCard() {
    const colDiv = document.createElement('div');
    colDiv.classList.add('col');
    
    colDiv.innerHTML = `
        <div class="card h-100 note-plus" data-bs-toggle="modal" data-bs-target="#addNoteModal">
            <div class="card-body d-flex flex-column justify-content-center align-items-center">
                <i class="bi bi-plus-circle mb-2" style="font-size: 2.5rem;"></i>
                <span>Add New Note</span>
            </div>
        </div>
    `;
    return colDiv;
}

/**
 * DOM: Create single note card
 */
function createNoteElement(note) {
  const colDiv = document.createElement('div');
  colDiv.classList.add('col');

  const noteCard = document.createElement('div');
  noteCard.classList.add('card', 'h-100', 'note-card');
  noteCard.dataset.id = note.id;

  const cardBody = document.createElement('div');
  cardBody.classList.add('card-body');
  cardBody.addEventListener('click', () => showViewModal(note));

  const title = document.createElement('h5');
  title.classList.add('card-title', 'note-title-main');
  title.textContent = note.title;

  const description = document.createElement('p');
  description.classList.add('card-text', 'note-excerpt');
  description.textContent = note.content;

  const dateSpan = document.createElement('small');
  dateSpan.classList.add('text-muted-custom', 'd-block', 'mt-2');
  dateSpan.textContent = `Created: ${formatNoteDate(note.created_at)}`;

  cardBody.appendChild(title);
  cardBody.appendChild(description);
  cardBody.appendChild(dateSpan);

  const cardFooter = document.createElement('div');
  cardFooter.classList.add('card-footer', 'note-actions-bar');

  const editButton = document.createElement('button');
  editButton.classList.add('btn-action', 'edit');
  editButton.innerHTML = '<i class="bi bi-pencil-square"></i>';
  editButton.onclick = (e) => { e.stopPropagation(); showEditModal(note); };

  const deleteButton = document.createElement('button');
  deleteButton.classList.add('btn-action', 'delete');
  deleteButton.innerHTML = '<i class="bi bi-trash3"></i>';
  deleteButton.onclick = (e) => { e.stopPropagation(); showDeleteModal(note.id); };

  cardFooter.appendChild(editButton);
  cardFooter.appendChild(deleteButton);

  noteCard.appendChild(cardBody);
  noteCard.appendChild(cardFooter);
  colDiv.appendChild(noteCard);

  return colDiv;
}

/**
 * DOM: Render list of notes
 */
async function renderNotes() {
  const notes = await getNotes();
  notesList.innerHTML = '';
  
  // Always add the Plus card first
  notesList.appendChild(createPlusCard());

  notes.forEach((note) => {
    const noteElement = createNoteElement(note);
    notesList.appendChild(noteElement);
  });
}

function showViewModal(note) {
  viewNoteTitle.textContent = note.title;
  viewNoteDescription.textContent = note.content;
  viewNoteDate.textContent = `Created: ${formatNoteDate(note.created_at)}`;
  viewNoteModal.show();
}

function showEditModal(note) {
  editNoteIdInput.value = note.id;
  editNoteTitleInput.value = note.title;
  editNoteDescriptionInput.value = note.content;
  editNoteModal.show();
}

function showDeleteModal(noteId) {
  deleteNoteIdInput.value = noteId;
  deleteConfirmModal.show();
}

/**
 * API: Update existing note
 */
async function handleSaveNoteChanges() {
  const id = editNoteIdInput.value;
  const newTitle = editNoteTitleInput.value.trim();
  const newDescription = editNoteDescriptionInput.value.trim();

  if (!newTitle) {
    alert('Title cannot be empty.');
    return;
  }

  try {
    showLoader();
    const response = await fetch(`/api/v1/notes/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: newTitle, content: newDescription }),
    });

    if (!response.ok) throw new Error('Update failed');

    await renderNotes();
    editNoteModal.hide();
  } catch (error) {
    console.error('Update error:', error);
    alert('Error updating note');
  } finally {
    hideLoader();
  }
}

/**
 * API: Delete note
 */
async function handleConfirmDelete() {
  const id = deleteNoteIdInput.value;
  try {
    showLoader();
    const response = await fetch(`/api/v1/notes/${id}`, { method: 'DELETE' });

    if (!response.ok) throw new Error('Delete failed');

    await renderNotes();
    deleteConfirmModal.hide();
  } catch (error) {
    console.error('Delete error:', error);
    alert('Error deleting note');
  } finally {
    hideLoader();
  }
}

/**
 * API: Create new note
 */
async function addNote() {
  const title = noteTitleInput.value.trim();
  const description = noteDescInput.value.trim();

  if (!title) {
    alert('Please enter a title.');
    noteTitleInput.focus();
    return;
  }

  try {
    showLoader();
    const response = await fetch('/api/v1/notes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: title, content: description }),
    });

    if (!response.ok) throw new Error('Creation failed');

    noteTitleInput.value = '';
    noteDescInput.value = '';
    addNoteModal.hide();
    await renderNotes();
  } catch (error) {
    console.error('Add error:', error);
    alert('Error adding note');
  } finally {
    hideLoader();
  }
}

// Initializing application
document.addEventListener('DOMContentLoaded', () => {
  addNoteModal = new bootstrap.Modal(addNoteModalElement);
  viewNoteModal = new bootstrap.Modal(viewNoteModalElement);
  editNoteModal = new bootstrap.Modal(editNoteModalElement);
  deleteConfirmModal = new bootstrap.Modal(deleteConfirmModalElement);

  renderNotes();
});

// Event Listeners
addNoteBtn.addEventListener('click', addNote);
saveEditBtn.addEventListener('click', handleSaveNoteChanges);
confirmDeleteBtn.addEventListener('click', handleConfirmDelete);

// Logout handling
document.querySelector('a[href="/api/v1/logout"]').addEventListener('click', (e) => {
    e.preventDefault();
    showLoader();
    window.location.href = '/api/v1/logout';
});