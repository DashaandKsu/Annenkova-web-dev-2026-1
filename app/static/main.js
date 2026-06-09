document.addEventListener('DOMContentLoaded', function () {
  var deleteModalElement = document.getElementById('deleteBookModal');
  if (!deleteModalElement) {
    return;
  }

  var deleteModal = new bootstrap.Modal(deleteModalElement);
  var deleteForm = document.getElementById('deleteBookForm');
  var deleteTitle = document.getElementById('deleteBookTitle');

  document.querySelectorAll('.js-delete-book-btn').forEach(function (button) {
    button.addEventListener('click', function () {
      var bookId = button.getAttribute('data-book-id');
      deleteForm.action = '/books/' + bookId + '/delete';
      deleteTitle.textContent = button.getAttribute('data-book-title');
      deleteModal.show();
    });
  });
});
