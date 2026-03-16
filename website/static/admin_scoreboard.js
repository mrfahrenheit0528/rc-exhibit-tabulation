const updateScoreboard = async () => {
    try {
        const programId = document.getElementById('program-filter').value;
        const response = await fetch(`/admin/api/scoreboard?program_id=${programId}`);
        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        const timerSpan = document.getElementById('refresh-timer');

        // 1. Update Overall Scoreboard
        const overallBody = document.getElementById('scoreboard-body');
        overallBody.innerHTML = '';
        
        if (data.overall.length === 0) {
            overallBody.innerHTML = `<tr><td colspan="4" style="padding: 2rem; text-align: center;">No scores calculated yet.</td></tr>`;
        } else {
            data.overall.forEach((team, index) => {
                overallBody.innerHTML += `
                    <tr class="fade-in-row" style="border-bottom: 1px solid #eee; ${index === 0 ? 'background-color: #f3e5f5;' : ''}">
                        <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem; color: var(--primary-color);">${team.rank}</td>
                        <td style="padding: 1rem; font-weight: bold;">${team.name}</td>
                        <td style="padding: 1rem;">${team.program}</td>
                        <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem;">${team.total_score}</td>
                    </tr>`;
            });
        }

        // 2. Update Category Scoreboards
        for (const [catId, catTeams] of Object.entries(data.categories)) {
            const catBody = document.getElementById(`cat-body-${catId}`);
            if (catBody) {
                catBody.innerHTML = '';
                if (catTeams.length === 0) {
                    catBody.innerHTML = `<tr><td colspan="4" style="padding: 2rem; text-align: center;">No scores calculated yet.</td></tr>`;
                } else {
                    catTeams.forEach((team, index) => {
                        catBody.innerHTML += `
                            <tr class="fade-in-row" style="border-bottom: 1px solid #eee; ${index === 0 ? 'background-color: #f3e5f5;' : ''}">
                                <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem; color: var(--primary-color);">${team.rank}</td>
                                <td style="padding: 1rem; font-weight: bold;">${team.name}</td>
                                <td style="padding: 1rem;">${team.program}</td>
                                <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem;">${team.score}</td>
                            </tr>`;
                    });
                }
            }
        }

        // Update timestamp
        const now = new Date();
        timerSpan.innerText = `Last updated: ${now.toLocaleTimeString()}`;
        timerSpan.style.color = '#28a745'; // Green for success

    } catch (error) {
        console.error('Error fetching scores:', error);
        const timerSpan = document.getElementById('refresh-timer');
        timerSpan.innerText = 'Connection lost. Retrying...';
        timerSpan.style.color = '#dc3545'; // Red for error
    }
};

// Poll every 3 seconds
setInterval(updateScoreboard, 3000);

// Fetch immediately on load so we don't wait 3 seconds for the first render
updateScoreboard(); 

// Update immediately on filter change
document.getElementById('program-filter').addEventListener('change', updateScoreboard);