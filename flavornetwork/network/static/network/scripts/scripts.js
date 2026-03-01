// Function to handle star ratings for recipes.
function initRating() {
    const stars = [
        document.getElementById('first'),
        document.getElementById('second'),
        document.getElementById('third'),
        document.getElementById('fourth'),
        document.getElementById('fifth'),
    ];

    const form = document.querySelector('.rate-form');
    const scoreEl = document.querySelector('.ratings');
    const csrf = document.getElementsByName('csrfmiddlewaretoken');

    // Map star id strings to numeric values and back.
    const idToNum = { first: 1, second: 2, third: 3, fourth: 4, fifth: 5 };
    const numToId = { 1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth' };

    // Highlight stars up to the selected index.
    const highlightStars = (selectedId) => {
        const target = idToNum[selectedId] || 0;
        stars.forEach((star, i) => {
            star.classList.toggle('checked', i < target);
        });
    };

    // Restore existing score on page load.
    const existingScore = parseInt(scoreEl.dataset.score, 10);
    if (existingScore >= 1 && existingScore <= 5) {
        highlightStars(numToId[existingScore]);
    }

    // Track currently selected score.
    let selectedScore = 0;

    // Single submit handler (registered once).
    let isSubmitted = false;
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        if (isSubmitted || selectedScore === 0) return;
        isSubmitted = true;

        $.ajax({
            type: 'POST',
            url: `/network/recipes/${form.dataset.recipeId}/rate/`,
            data: {
                'csrfmiddlewaretoken': csrf[0].value,
                'recipe_id': form.dataset.recipeId,
                'score': selectedScore,
            },
            success: () => {
                // Fetch updated average rating.
                fetch(window.location.href)
                    .then(response => response.text())
                    .then(html => {
                        const parser = new DOMParser();
                        const doc = parser.parseFromString(html, 'text/html');
                        const newRating = doc.querySelector('.average-rating span');
                        if (newRating) {
                            document.querySelector('.average-rating span').textContent = newRating.textContent;
                        }
                    });
            },
            error: (error) => {
                console.error('Error submitting rating:', error);
                isSubmitted = false; // Allow retry on error.
            }
        });
    });

    // Click handler on each star.
    stars.forEach((star) => {
        star.addEventListener('click', (event) => {
            const starId = event.target.id;
            highlightStars(starId);
            selectedScore = idToNum[starId] || 0;
            isSubmitted = false; // Allow re-submission after changing score.
        });
    });
}
