document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('form');
    const submitBtn = document.querySelector('button[type="submit"]');
    const offlineAlert = document.getElementById('offline-alert');
    const restoredAlert = document.getElementById('restored-alert');
    // teamId and panelId are expected to be defined in global scope from the template
    const storageKey = `scores_panel_${panelId}_team_${teamId}`;

    // Load saved scores from LocalStorage
    const loadSavedScores = () => {
        const savedData = localStorage.getItem(storageKey);
        if (savedData) {
            const scores = JSON.parse(savedData);
            let restoredCount = 0;

            Object.keys(scores).forEach(key => {
                const input = document.querySelector(`input[name="${key}"]`);
                const output = document.querySelector(`#output_${key.split('_')[1]}`);

                if (input && input.value !== scores[key]) {
                    input.value = scores[key];
                    if (output) output.innerText = scores[key];
                    restoredCount++;
                }
            });

            if (restoredCount > 0) {
                restoredAlert.style.display = 'block';
                setTimeout(() => restoredAlert.style.display = 'none', 5000);
            }
        }
    };

    // Save scores to LocalStorage on input
    const saveScores = () => {
        const formData = new FormData(form);
        const scores = {};
        for (let [key, value] of formData.entries()) {
            if (key.startsWith('score_')) {
                scores[key] = value;
            }
        }
        localStorage.setItem(storageKey, JSON.stringify(scores));
    };

    // Clear LocalStorage on successful submit
    form.addEventListener('submit', (e) => {
        if (!navigator.onLine) {
            e.preventDefault();
            alert("You are offline. Cannot submit scores.");
            return;
        }
        localStorage.removeItem(storageKey);
    });

    // Listen for input changes
    form.addEventListener('input', saveScores);

    // Connection Status Handling
    const updateOnlineStatus = () => {
        if (navigator.onLine) {
            offlineAlert.style.display = 'none';
            submitBtn.disabled = false;
            submitBtn.innerText = 'Submit Scores';
            submitBtn.style.opacity = '1';
            submitBtn.style.cursor = 'pointer';
        } else {
            offlineAlert.style.display = 'block';
            submitBtn.disabled = true;
            submitBtn.innerText = 'Waiting for Connection...';
            submitBtn.style.opacity = '0.7';
            submitBtn.style.cursor = 'not-allowed';
        }
    };

    window.addEventListener('online', updateOnlineStatus);
    window.addEventListener('offline', updateOnlineStatus);

    // Initial checks
    loadSavedScores();
    updateOnlineStatus();
});
