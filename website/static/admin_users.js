const roleSelect = document.getElementById('role-select');
const programGroup = document.getElementById('program-select-group');

roleSelect.addEventListener('change', function () {
    if (this.value === 'admin') {
        programGroup.style.display = 'none';
    } else {
        programGroup.style.display = 'block';
    }
});
