document.addEventListener('DOMContentLoaded', () => {
    
    // --- 1. Target Field 'Other' Toggle (နယ်ပယ် အခြား ရွေးရန်) ---
    const targetSelect = document.getElementById('target-field-select');
    const targetOther = document.getElementById('target-field-other');
    if (targetSelect && targetOther) {
        targetSelect.addEventListener('change', (e) => {
            if (e.target.value === 'Other') {
                targetOther.classList.remove('d-none');
                targetOther.required = true;
            } else {
                targetOther.classList.add('d-none');
                targetOther.required = false;
            }
        });
    }

    // --- 2. Work Experience Yes/No Toggle (အတွေ့အကြုံ ရှိ/မရှိ ရွေးရန်) [ပြင်ဆင်ပြီး] ---
    const expYes = document.getElementById('exp_yes');
    const expNo = document.getElementById('exp_no');
    const expSection = document.getElementById('work-exp-section');
    
    function toggleExpSection() {
        if (!expSection) return;
        const expInputs = expSection.querySelectorAll('input'); // အတွေ့အကြုံ အကွက်များအားလုံးကို ယူမည်

        if (expYes && expYes.checked) {
            expSection.classList.remove('d-none');
            // Yes ရွေးရင် အကွက်တွေကို ပြန်ဖွင့်ပေးမည်
            expInputs.forEach(input => input.disabled = false); 
        } else if (expSection) {
            expSection.classList.add('d-none');
            // No ရွေးရင် အကွက်တွေကို ပိတ်ပစ်မည် (Validation Error လုံးဝ မတက်တော့ပါ)
            expInputs.forEach(input => input.disabled = true);
        }
    }
    if (expYes && expNo) {
        expYes.addEventListener('change', toggleExpSection);
        expNo.addEventListener('change', toggleExpSection);
        // Page စစချင်း Load လုပ်ချိန်မှာလည်း အခြေအနေကို တစ်ခါတည်း စစ်ဆေးပေးမည်
        toggleExpSection();
    }

    // --- 3. Dynamic Work Experience Addition (အတွေ့အကြုံ အသစ်ထပ်ပေါင်းရန်) ---
    const addExpBtn = document.getElementById('add-exp-btn');
    const expContainer = document.getElementById('experience-container');

    if (addExpBtn && expContainer) {
        addExpBtn.addEventListener('click', () => {
            const block = document.createElement('div');
            block.className = 'experience-block border rounded p-3 mb-3 position-relative';
            block.innerHTML = `
                <button type="button" class="btn-close remove-exp-btn position-absolute top-0 end-0 m-2" aria-label="Close"></button>
                <div class="row">
                    <div class="col-md-4">
                        <label class="form-label small text-muted">${trans.job_title}</label>
                        <input type="text" class="form-control form-control-sm" name="exp_title[]" required>
                    </div>
                    <div class="col-md-4">
                        <label class="form-label small text-muted">${trans.company}</label>
                        <input type="text" class="form-control form-control-sm" name="exp_company[]" required>
                    </div>
                    <div class="col-md-4">
                        <label class="form-label small text-muted">${trans.duration}</label>
                        <input type="text" class="form-control form-control-sm" name="exp_duration[]" required>
                    </div>
                </div>
            `;
            expContainer.appendChild(block);
        });

        expContainer.addEventListener('click', (e) => {
            if (e.target.classList.contains('remove-exp-btn')) {
                e.target.closest('.experience-block').remove();
            }
        });
    }

    // --- 4. Interactive Tag Inputs (Skills, Interests များကို Tag ပြောင်းရန်) ---
    function setupTagInput(inputId, wrapperId, hiddenId) {
        const input = document.getElementById(inputId);
        const wrapper = document.getElementById(wrapperId);
        const hiddenInput = document.getElementById(hiddenId);
        
        if (!input || !wrapper || !hiddenInput) return;

        let tags = hiddenInput.value.split(',').map(t => t.trim()).filter(t => t !== '');

        function renderTags() {
            // Remove existing tags in DOM
            wrapper.querySelectorAll('.tag-badge').forEach(el => el.remove());
            
            // Re-create tags
            tags.forEach((tag, index) => {
                const span = document.createElement('span');
                span.className = 'tag-badge';
                span.innerHTML = `${tag} <i class="fa-solid fa-xmark remove-tag" data-index="${index}"></i>`;
                wrapper.insertBefore(span, input);
            });
            
            // Update hidden input
            hiddenInput.value = tags.join(', ');
        }

        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ',') {
                e.preventDefault();
                const value = input.value.trim().replace(',', '');
                if (value && !tags.includes(value)) {
                    tags.push(value);
                    input.value = '';
                    renderTags();
                }
            }
        });

        wrapper.addEventListener('click', (e) => {
            if (e.target.classList.contains('remove-tag')) {
                const index = e.target.getAttribute('data-index');
                tags.splice(index, 1);
                renderTags();
            }
        });

        // Prevent form submit on enter inside tag input
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') e.preventDefault();
        });

        // Initial render
        renderTags();
    }

    setupTagInput('skills-input', 'skills-wrapper', 'skills-hidden');
    setupTagInput('interests-input', 'interests-wrapper', 'interests-hidden');
    setupTagInput('preferences-input', 'preferences-wrapper', 'preferences-hidden');
});