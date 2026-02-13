const updateScoreboard = async () => {
    try {
        const programId = document.getElementById('program-filter').value;
        const response = await fetch(`/admin/api/scoreboard?program_id=${programId}`);
        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        const tbody = document.getElementById('scoreboard-body');
        const timerSpan = document.getElementById('refresh-timer');

        // Clear existing content
        tbody.innerHTML = '';

        if (data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="4" style="padding: 2rem; text-align: center;">No scores calculated yet.</td>
                </tr>`;
        } else {
            data.forEach((team, index) => {
                const row = document.createElement('tr');
                row.style.borderBottom = '1px solid #eee';
                row.classList.add('fade-in-row'); // Add animation class

                // Highlight 1st place
                if (index === 0) {
                    row.style.backgroundColor = '#f3e5f5';
                }

                row.innerHTML = `
                    <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem; color: var(--primary-color);">${team.rank}</td>
                    <td style="padding: 1rem; font-weight: bold;">${team.name}</td>
                    <td style="padding: 1rem;">${team.program}</td>
                    <td style="padding: 1rem; font-weight: bold; font-size: 1.2rem;">${team.total_score}</td>
                `;
                tbody.appendChild(row);
            });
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

// Update immediately on filter change
document.getElementById('program-filter').addEventListener('change', updateScoreboard);
