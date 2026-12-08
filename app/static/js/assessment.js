document.addEventListener('DOMContentLoaded', () => {
    let currentStep = 1;
    const totalSteps = 8;
    
    const btnNext = document.getElementById('btn-next');
    const btnPrev = document.getElementById('btn-prev');
    const btnSubmit = document.getElementById('btn-submit');
    
    const stepIndicator = document.getElementById('current-step');
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');

    // --- NEW: Handle Q3 Slider Percentage ---
    const q3Slider = document.getElementById('q3');
    const q3Val = document.getElementById('q3-val');
    if (q3Slider && q3Val) {
        q3Slider.addEventListener('input', (e) => {
            q3Val.innerText = e.target.value + '%';
        });
    }

    // --- NEW: Handle "Other" Radio Buttons and Text Boxes ---
    const allRadios = document.querySelectorAll('input[type="radio"]');
    allRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            const questionName = e.target.name; // e.g., 'q1'
            const otherInputBox = document.getElementById(`${questionName}-other-text`);
            
            if (otherInputBox) {
                if (e.target.value === 'Other') {
                    otherInputBox.classList.remove('d-none');
                    otherInputBox.required = true;
                    otherInputBox.focus(); // Auto focus on the text box
                } else {
                    otherInputBox.classList.add('d-none');
                    otherInputBox.required = false;
                }
            }
        });
    });

    function updateUI() {
        for(let i = 1; i <= totalSteps; i++) {
            const stepEl = document.getElementById(`step-${i}`);
            if(stepEl) stepEl.classList.add('d-none');
        }
        
        const currentEl = document.getElementById(`step-${currentStep}`);
        if(currentEl) currentEl.classList.remove('d-none');
        
        stepIndicator.innerText = currentStep;
        const percentage = Math.round((currentStep / totalSteps) * 100);
        progressBar.style.width = `${percentage}%`;
        progressText.innerText = `${percentage}%`;
        
        if (currentStep === 1) {
            btnPrev.classList.add('d-none');
        } else {
            btnPrev.classList.remove('d-none');
        }
        
        if (currentStep === totalSteps) {
            btnNext.classList.add('d-none');
            btnSubmit.classList.remove('d-none');
        } else {
            btnNext.classList.remove('d-none');
            btnSubmit.classList.add('d-none');
        }
    }

    btnNext.addEventListener('click', () => {
        if (currentStep < totalSteps) {
            currentStep++;
            updateUI();
        }
    });

    btnPrev.addEventListener('click', () => {
        if (currentStep > 1) {
            currentStep--;
            updateUI();
        }
    });

    btnSubmit.addEventListener('click', () => {
        const formData = new FormData(document.getElementById('assessment-form'));
        let answers = Object.fromEntries(formData.entries());
        
        // --- NEW: Replace 'Other' with the actual text typed by user ---
        for (let key in answers) {
            if (answers[key] === 'Other') {
                const customText = document.getElementById(`${key}-other-text`).value;
                answers[key] = customText || 'Other (Not Specified)'; 
            }
        }
        
        btnSubmit.disabled = true;
        btnSubmit.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Submitting...';

        fetch('/assessment/take', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ answers: answers })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === 'success') {
                alert('Assessment completed! AI Analysis will be added in Phase 3.');
                window.location.href = '/dashboard/profile';
            }
        });
    });
});