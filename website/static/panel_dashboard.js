const searchInput = document.getElementById('team-search');
const teamCards = document.querySelectorAll('.team-card');
const noResultsMessage = document.getElementById('no-results-message');

searchInput.addEventListener('input', function () {
    const searchTerm = this.value.toLowerCase().trim();
    let visibleCount = 0;

    teamCards.forEach(card => {
        const teamName = card.getAttribute('data-team-name');

        if (teamName.includes(searchTerm)) {
            card.style.display = '';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });

    // Show/hide "no results" message
    if (visibleCount === 0 && teamCards.length > 0) {
        noResultsMessage.style.display = 'block';
    } else {
        noResultsMessage.style.display = 'none';
    }
});
