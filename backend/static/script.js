console.log("🌿 Plant AI Script Loaded v5");

document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const previewContainer = document.getElementById('preview-container');
    const imagePreview = document.getElementById('image-preview');
    const removeBtn = document.getElementById('remove-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultsCard = document.getElementById('results-card');
    const loadingOverlay = document.getElementById('loading-overlay');

    // Views
    const successView = document.getElementById('success-view');
    const uncertainView = document.getElementById('uncertain-view');
    const alternativesListEl = document.getElementById('alternatives-list');

    // Info Fields
    const plantNameEl = document.getElementById('plant-name');
    const confidenceBadgeEl = document.getElementById('confidence-badge');
    const scientificNameEl = document.getElementById('scientific-name');
    const descriptionTextEl = document.getElementById('description-text');
    const usesListEl = document.getElementById('uses-list');
    const howToUseListEl = document.getElementById('how-to-use-list');

    let currentFile = null;

    // Check if critical elements exist
    if (!dropZone || !analyzeBtn || !fileInput) {
        console.error("❌ Critical DOM elements missing!");
        return;
    }

    // --- Event Listeners ---
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    removeBtn.addEventListener('click', () => {
        console.log("🗑 Remove clicked");
        currentFile = null;
        fileInput.value = '';
        previewContainer.classList.add('hidden');
        dropZone.classList.remove('hidden');
        if (resultsCard) resultsCard.classList.remove('visible');
        setTimeout(() => { if (resultsCard) resultsCard.classList.add('hidden'); }, 300);
        analyzeBtn.disabled = true;
    });

    analyzeBtn.addEventListener('click', async () => {
        console.log("🔍 Analyze clicked");
        if (!currentFile) {
            console.warn("⚠️ No file selected");
            return;
        }

        if (loadingOverlay) loadingOverlay.classList.remove('hidden');

        const formData = new FormData();
        formData.append('file', currentFile);

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            console.log("✅ API Response:", data);

            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                updateUI(data);
            }
        } catch (error) {
            console.error('❌ Request Error:', error);
            alert('An error occurred during analysis.');
        } finally {
            if (loadingOverlay) loadingOverlay.classList.add('hidden');
        }
    });

    // --- Helpers ---
    function handleFile(file) {
        console.log("📂 File selected:", file.name);
        if (!file.type.startsWith('image/')) {
            alert('Please upload an image file (JPG, PNG).');
            return;
        }

        currentFile = file;
        const reader = new FileReader();
        reader.onload = (e) => {
            if (imagePreview) imagePreview.src = e.target.result;
            dropZone.classList.add('hidden');
            previewContainer.classList.remove('hidden');
            analyzeBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    function updateUI(data) {
        if (!successView || !uncertainView) {
            console.error("View elements missing");
            return;
        }

        if (data.status === 'uncertain') {
            // UNCERTAIN MODE
            successView.classList.add('hidden');
            uncertainView.classList.remove('hidden');

            if (alternativesListEl) {
                alternativesListEl.innerHTML = '';
                data.alternatives.forEach(alt => {
                    const li = document.createElement('li');
                    li.className = 'alternative-item';
                    li.innerHTML = `
                        <span class="alt-name">${alt.class}</span>
                        <span class="alt-conf">${(alt.confidence * 100).toFixed(1)}%</span>
                    `;
                    alternativesListEl.appendChild(li);
                });
            }

        } else {
            // SUCCESS MODE
            uncertainView.classList.add('hidden');
            successView.classList.remove('hidden');

            if (plantNameEl) plantNameEl.textContent = data.class;
            if (scientificNameEl) scientificNameEl.textContent = data.scientific_name;
            if (confidenceBadgeEl) {
                confidenceBadgeEl.textContent = `${(data.confidence * 100).toFixed(1)}% Match`;
                // Color Logic
                if (data.confidence > 0.8) confidenceBadgeEl.style.background = '#4CAF50';
                else if (data.confidence > 0.6) confidenceBadgeEl.style.background = '#FF9800';
                else confidenceBadgeEl.style.background = '#F44336';
            }
            if (descriptionTextEl) descriptionTextEl.textContent = data.description;

            // Uses
            if (usesListEl) {
                usesListEl.innerHTML = '';
                const uses = data.uses || [];
                if (uses.length > 0) {
                    uses.forEach(use => {
                        const li = document.createElement('li');
                        li.textContent = use;
                        usesListEl.appendChild(li);
                    });
                } else {
                    usesListEl.innerHTML = '<li>No specific uses listed.</li>';
                }
            }

            // How To Use
            if (howToUseListEl) {
                howToUseListEl.innerHTML = '';
                const methods = data.how_to_use || [];
                if (methods.length > 0) {
                    methods.forEach(m => {
                        const li = document.createElement('li');
                        li.textContent = m;
                        howToUseListEl.appendChild(li);
                    });
                } else {
                    howToUseListEl.innerHTML = '<li>Consult a specialist.</li>';
                }
            }
        }

        // Reveal Card
        if (resultsCard) {
            resultsCard.classList.remove('hidden');
            setTimeout(() => resultsCard.classList.add('visible'), 50);
        }
    }
});
