document.addEventListener('DOMContentLoaded', () => {
    const budgetInput = document.getElementById('budgetInput');
    const setBudgetBtn = document.getElementById('setBudgetBtn');
    const categoryInput = document.getElementById('categoryInput');
    const amountInput = document.getElementById('amountInput');
    const noteInput = document.getElementById('noteInput');
    const addExpenseBtn = document.getElementById('addExpenseBtn');

    const expensesTodayAmount = document.getElementById('expensesTodayAmount');
    const summaryDate = document.getElementById('summaryDate');
    const summarySpent = document.getElementById('summarySpent');
    const summaryBudget = document.getElementById('summaryBudget');
    const summaryRemaining = document.getElementById('summaryRemaining');
    const refreshSummaryBtn = document.getElementById('refreshSummaryBtn');
    const recentExpensesList = document.getElementById('recentExpensesList');
    const deleteBtn = document.getElementById('deleteBtn');

    const viewAllBtn = document.getElementById('viewAllBtn');
    const allExpensesSection = document.getElementById('allExpensesSection');
    const allExpensesList = document.getElementById('allExpensesList');
    const searchCategoryInput = document.getElementById('searchCategoryInput');
    const searchDateInput = document.getElementById('searchDateInput');
    const searchExpensesBtn = document.getElementById('searchExpensesBtn');
    const clearSearchBtn = document.getElementById('clearSearchBtn');

    let recentExpenses = [];

    async function getResponse(response) {
        let result = {};
        try {
            result = await response.json();
        } catch (error) {
            result = {};
        }

        if (!response.ok) {
            throw new Error(result.message || `Request failed (${response.status}).`);
        }
        return result;
    }

    function formatAmount(value) {
        return Number(value).toFixed(2);
    }

    function currentFilters() {
        return {
            category: searchCategoryInput.value.trim(),
            date: searchDateInput.value
        };
    }

    async function refreshVisibleAllExpenses() {
        if (!allExpensesSection.hidden) {
            const filters = currentFilters();
            await fetchAllExpenses(filters.category, filters.date);
        }
    }

    async function fetchSummary() {
        try {
            const response = await fetch('/summary');
            const data = await getResponse(response);

            summaryDate.textContent = data.date;
            summarySpent.textContent = formatAmount(data.total_spent);
            summaryBudget.textContent = formatAmount(data.daily_budget);
            summaryRemaining.textContent = formatAmount(data.remaining);
            expensesTodayAmount.textContent = `₹ ${formatAmount(data.total_spent)}`;

            recentExpenses = data.expenses;
            updateRecentExpensesList();
        } catch (error) {
            alert('Unable to load summary: ' + error.message);
        }
    }

    function updateRecentExpensesList() {
        if (recentExpenses.length === 0) {
            recentExpensesList.value = 'No recent expenses.';
            return;
        }

        recentExpensesList.value = recentExpenses.map(expense => {
            const expenseDate = expense.date.split(' ')[0];
            const note = expense.note || 'No note';
            return `${expense.id} | ${expenseDate} | ${expense.category} | ₹${formatAmount(expense.amount)} | ${note}`;
        }).join('\n');
    }

    setBudgetBtn.addEventListener('click', async () => {
        const budget = Number(budgetInput.value);
        if (!Number.isFinite(budget) || budget <= 0) {
            alert('Please enter a valid positive daily budget.');
            return;
        }

        try {
            const response = await fetch('/set_budget', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ budget })
            });
            const result = await getResponse(response);
            alert(result.message);
            budgetInput.value = '';
            await fetchSummary();
        } catch (error) {
            alert('Unable to set budget: ' + error.message);
        }
    });

    addExpenseBtn.addEventListener('click', async () => {
        const category = categoryInput.value.trim();
        const amount = Number(amountInput.value);
        const note = noteInput.value.trim();

        if (!category) {
            alert('Please enter a category.');
            return;
        }
        if (category.length > 80) {
            alert('Category must be 80 characters or fewer.');
            return;
        }
        if (!amountInput.value || !Number.isFinite(amount) || amount <= 0) {
            alert('Please enter a valid positive amount.');
            return;
        }
        if (note.length > 300) {
            alert('Note must be 300 characters or fewer.');
            return;
        }

        try {
            const response = await fetch('/add_expense', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ category, amount, note })
            });
            const result = await getResponse(response);
            alert(result.message);

            categoryInput.value = '';
            amountInput.value = '';
            noteInput.value = '';

            await fetchSummary();
            await refreshVisibleAllExpenses();
        } catch (error) {
            alert('Unable to add expense: ' + error.message);
        }
    });

    refreshSummaryBtn.addEventListener('click', fetchSummary);

    async function deleteExpense(id) {
        if (!confirm(`Delete expense ID ${id}?`)) return;

        try {
            const response = await fetch(`/delete_expense/${id}`, {
                method: 'DELETE'
            });
            const result = await getResponse(response);
            alert(result.message);
            await fetchSummary();
            await refreshVisibleAllExpenses();
        } catch (error) {
            alert('Unable to delete expense: ' + error.message);
        }
    }

    deleteBtn.addEventListener('click', async () => {
        if (recentExpenses.length === 0) {
            alert('No recent expenses to delete.');
            return;
        }

        const id = prompt('Enter the ID of the expense you want to delete:');
        if (id === null || id.trim() === '') return;

        const expenseId = Number(id);
        if (!Number.isInteger(expenseId) || expenseId <= 0) {
            alert('Please enter a valid expense ID.');
            return;
        }

        await deleteExpense(expenseId);
    });

    async function editExpense(expense) {
        const category = prompt('Enter updated category:', expense.category);
        if (category === null) return;
        if (!category.trim() || category.trim().length > 80) {
            alert('Category must contain 1–80 characters.');
            return;
        }

        const amountText = prompt('Enter updated amount:', expense.amount);
        if (amountText === null) return;
        const amount = Number(amountText);
        if (!amountText.trim() || !Number.isFinite(amount) || amount <= 0) {
            alert('Please enter a valid positive amount.');
            return;
        }

        const note = prompt('Enter updated note:', expense.note || '');
        if (note === null) return;
        if (note.length > 300) {
            alert('Note must be 300 characters or fewer.');
            return;
        }

        try {
            const response = await fetch(`/edit_expense/${expense.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    category: category.trim(),
                    amount,
                    note: note.trim()
                })
            });
            const result = await getResponse(response);
            alert(result.message);
            await fetchSummary();
            await refreshVisibleAllExpenses();
        } catch (error) {
            alert('Unable to edit expense: ' + error.message);
        }
    }

    async function fetchAllExpenses(category = '', expenseDate = '') {
        try {
            const params = new URLSearchParams();
            if (category) params.set('category', category);
            if (expenseDate) params.set('date', expenseDate);

            const queryString = params.toString();
            const url = queryString ? `/all_expenses?${queryString}` : '/all_expenses';
            const response = await fetch(url);
            const data = await getResponse(response);

            allExpensesList.replaceChildren();

            if (data.expenses.length === 0) {
                allExpensesList.textContent = 'No matching expenses found.';
                return;
            }

            data.expenses.forEach(expense => {
                const item = document.createElement('div');
                item.className = 'expense-item';

                const details = document.createElement('p');
                details.textContent =
                    `ID: ${expense.id} | ${expense.date} | ${expense.category} | ₹${formatAmount(expense.amount)} | ${expense.note || 'No note'}`;

                const editButton = document.createElement('button');
                editButton.type = 'button';
                editButton.textContent = 'Edit';
                editButton.className = 'blue-btn';
                editButton.addEventListener('click', () => editExpense(expense));

                const removeButton = document.createElement('button');
                removeButton.type = 'button';
                removeButton.textContent = 'Delete';
                removeButton.className = 'red-btn';
                removeButton.addEventListener('click', () => deleteExpense(expense.id));

                item.append(details, editButton, removeButton);
                allExpensesList.appendChild(item);
            });
        } catch (error) {
            allExpensesList.textContent = 'Unable to load expenses. Please refresh and try again.';
            alert('Unable to load all expenses: ' + error.message);
        }
    }

    searchExpensesBtn.addEventListener('click', async () => {
        await fetchAllExpenses(
            searchCategoryInput.value.trim(),
            searchDateInput.value
        );
    });

    clearSearchBtn.addEventListener('click', async () => {
        searchCategoryInput.value = '';
        searchDateInput.value = '';
        await fetchAllExpenses();
    });

    viewAllBtn.addEventListener('click', async () => {
        if (allExpensesSection.hidden) {
            allExpensesSection.hidden = false;
            viewAllBtn.textContent = 'Hide All';
            await fetchAllExpenses();
        } else {
            allExpensesSection.hidden = true;
            viewAllBtn.textContent = 'View All';
        }
    });

    fetchSummary();
});
