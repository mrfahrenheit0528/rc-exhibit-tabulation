const programFilter = document.getElementById('program-filter');

async function updateTeamsList() {
    const programId = programFilter.value;

    try {
        const response = await fetch(`/admin/api/teams?program_id=${programId}`);
        if (!response.ok) throw new Error('Failed to fetch teams');

        const teams = await response.json();
        const tbody = document.getElementById('teams-tbody');

        // Clear existing content
        tbody.innerHTML = '';

        if (teams.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="3" style="padding: 0.5rem; color: #888;">No teams found.</td>
                </tr>`;
        } else {
            teams.forEach(team => {
                // Create main row
                const mainRow = document.createElement('tr');
                mainRow.style.borderBottom = '1px solid #eee';
                mainRow.innerHTML = `
                    <td style="padding: 0.5rem; font-weight: bold;">${team.name}</td>
                    <td style="padding: 0.5rem;">${team.program_code}</td>
                    <td style="padding: 0.5rem;">
                        <button class="btn"
                            style="background-color: #ffc107; color: #000; padding: 0.25rem 0.5rem; font-size: 0.8rem;"
                            onclick="const el = document.getElementById('edit-team-${team.id}'); el.style.display = (el.style.display === 'block') ? 'none' : 'block'">Edit</button>
                        
                        <form method="POST" style="display:inline;">
                            <input type="hidden" name="delete" value="true">
                            <input type="hidden" name="id" value="${team.id}">
                            <button type="submit" class="btn"
                                style="background-color: #dc3545; padding: 0.25rem 0.5rem; font-size: 0.8rem;"
                                onclick="return confirm('Delete ${team.name}?')">Delete</button>
                        </form>
                    </td>
                `;
                tbody.appendChild(mainRow);

                // Create edit form row
                const editRow = document.createElement('tr');
                editRow.innerHTML = `
                    <td colspan="3" style="padding: 0;">
                        <div id="edit-team-${team.id}" class="edit-form">
                            <h4>Edit Team: ${team.name}</h4>
                            <form method="POST">
                                <input type="hidden" name="edit" value="true">
                                <input type="hidden" name="id" value="${team.id}">
                                <div class="form-group">
                                    <label>Team Name</label>
                                    <input type="text" name="name" value="${team.name}" required>
                                </div>
                                <div class="form-group">
                                    <label>Program</label>
                                    <select name="program_id" required>
                                        ${programsData.map(prog => `
                                            <option value="${prog.id}" ${prog.id === team.program_id ? 'selected' : ''}>
                                                ${prog.code}
                                            </option>
                                        `).join('')}
                                    </select>
                                </div>
                                <button type="submit" class="btn">Update Team</button>
                            </form>
                        </div>
                    </td>
                `;
                tbody.appendChild(editRow);
            });
        }
    } catch (error) {
        console.error('Error fetching teams:', error);
    }
}

// Update on filter change
if (programFilter) {
    programFilter.addEventListener('change', updateTeamsList);
}
