// Main JavaScript logic

document.addEventListener('DOMContentLoaded', function () {
    console.log('GreenGrub App Loaded');

    // Scroll Animations
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.1
    };

    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('is-visible');
                observer.unobserve(entry.target); // Only animate once
            }
        });
    }, observerOptions);

    document.querySelectorAll('.fade-in-section').forEach(section => {
        observer.observe(section);
    });
});

// Builder logic will go here in specific block or check for element existence
const builderForm = document.getElementById('meal-builder-form');
if (builderForm) {
    builderForm.addEventListener('submit', function (e) {
        e.preventDefault();

        // Collect data
        const formData = new FormData(builderForm);
        const data = Object.fromEntries(formData.entries());

        // Show loading state
        const resultSection = document.getElementById('builder-result');
        resultSection.innerHTML = '<div class="text-center py-5"><div class="spinner-border text-success" role="status"></div><p class="mt-2">AI is analyzing your profile...</p></div>';
        resultSection.style.display = 'block';

        // Simulate AI delay for effect
        setTimeout(() => {
            fetch('/api/recommend', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            })
                .then(response => response.json())
                .then(meal => {
                    if (meal.error) {
                        resultSection.innerHTML = `< div class="alert alert-warning" > ${meal.error}</div > `;
                    } else {
                        renderMealResult(meal, resultSection);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    resultSection.innerHTML = '<div class="alert alert-danger">An error occurred. Please try again.</div>';
                });
        }, 1500); // 1.5s delay
    });
}

function renderMealResult(meal, container) {
    const sustClass = meal.sust_score >= 90 ? 'sust-high' : (meal.sust_score >= 80 ? 'sust-med' : 'sust-low');

    container.innerHTML = `
    < div class="card shadow-lg border-0 overflow-hidden" >
            <div class="card-header bg-success text-white py-3">
                <h4 class="mb-0"><i class="bi bi-stars"></i> We Found Your Perfect Meal!</h4>
            </div>
            <div class="card-body p-4">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h2 class="fw-bold text-dark mb-2">${meal.name}</h2>
                        <p class="text-muted lead">${meal.desc}</p>
                        
                        <div class="d-flex gap-3 mb-4">
                            <span class="badge bg-light text-dark border p-2"><i class="bi bi-fire"></i> ${meal.calories} kcal</span>
                            <span class="badge bg-light text-dark border p-2"><i class="bi bi-egg-fried"></i> ${meal.protein}g Protein</span>
                            <span class="badge bg-light text-dark border p-2"><i class="bi bi-tree"></i> ${meal.sust_score}/100 Eco Score</span>
                        </div>
                        
                        <div class="progress mb-3" style="height: 10px;">
                            <div class="progress-bar bg-success" role="progressbar" style="width: ${meal.protein}%" aria-valuenow="${meal.protein}" aria-valuemin="0" aria-valuemax="100" title="Protein"></div>
                            <div class="progress-bar bg-info" role="progressbar" style="width: ${meal.carbs}%" aria-valuenow="${meal.carbs}" aria-valuemin="0" aria-valuemax="100" title="Carbs"></div>
                            <div class="progress-bar bg-warning" role="progressbar" style="width: ${meal.fat}%" aria-valuenow="${meal.fat}" aria-valuemin="0" aria-valuemax="100" title="Fat"></div>
                        </div>
                        <small class="text-muted d-block mb-4">Macro Split: Protein / Carbs / Fat</small>
                    </div>
                    <div class="col-md-4 text-center">
                        <img src="https://source.unsplash.com/400x400/?${meal.name.replace(' ', ',')},food" class="img-fluid rounded-circle shadow mb-3" alt="${meal.name}" style="width: 200px; height: 200px; object-fit: cover;">
                        <button onclick="orderMeal(${meal.id})" class="btn btn-success btn-lg w-100 rounded-pill shadow-sm">
                            Order Now <i class="bi bi-arrow-right"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div >
    `;
}

function orderMeal(mealId) {
    if (!confirm("Confirm order for this meal?")) return;

    fetch('/api/order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ meal_id: mealId })
    })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                alert(data.message);
                window.location.href = '/dashboard';
            }
        });
}
