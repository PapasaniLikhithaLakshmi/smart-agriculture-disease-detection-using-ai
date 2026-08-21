/**
 * AgriDoctor AI – Frontend Script
 * Handles drag-and-drop upload, image preview, asynchronous AI prediction,
 * Chart.js dashboard visualizations, and scan deletion.
 */

document.addEventListener('DOMContentLoaded', () => {
    initDetectionUpload();
    initDashboardCharts();
    initHistoryFeatures();
});


/* ==========================================================================
   1. Detection & Image Upload Handling
   ========================================================================== */
function initDetectionUpload() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const cameraInput = document.getElementById('cameraInput');
    const previewContainer = document.getElementById('previewContainer');
    const dropzonePrompt = document.getElementById('dropzonePrompt');
    const imagePreview = document.getElementById('imagePreview');
    const previewFileName = document.getElementById('previewFileName');
    const previewFileSize = document.getElementById('previewFileSize');
    const removeImageBtn = document.getElementById('removeImageBtn');
    const qualityAlert = document.getElementById('qualityAlert');
    const qualityAlertMsg = document.getElementById('qualityAlertMsg');
    const detectionForm = document.getElementById('detectionForm');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const analyzeBtn = document.getElementById('analyzeBtn');

    if (!detectionForm) return;

    // Helper: Display image preview
    function displayFilePreview(file) {
        if (!file) return;

        // Extension check
        const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
        if (!validTypes.includes(file.type.toLowerCase())) {
            showQualityAlert("Please upload a valid crop-leaf image in JPG, JPEG, PNG or WEBP format.");
            return;
        }

        // Size check (10MB)
        if (file.size > 10 * 1024 * 1024) {
            showQualityAlert("Image size exceeds 10MB limit. Please choose a smaller photo.");
            return;
        }

        hideQualityAlert();

        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            previewFileName.textContent = file.name;
            previewFileSize.textContent = formatBytes(file.size);
            
            previewContainer.classList.remove('d-none');
            dropzonePrompt.classList.add('d-none');
        };
        reader.readAsDataURL(file);
    }

    // Helper: Reset image selection
    function resetImageSelection() {
        if (fileInput) fileInput.value = '';
        if (cameraInput) cameraInput.value = '';
        imagePreview.src = '#';
        previewContainer.classList.add('d-none');
        dropzonePrompt.classList.remove('d-none');
        hideQualityAlert();
    }

    function showQualityAlert(msg) {
        if (qualityAlert && qualityAlertMsg) {
            qualityAlertMsg.textContent = msg;
            qualityAlert.classList.remove('d-none');
        }
    }

    function hideQualityAlert() {
        if (qualityAlert) {
            qualityAlert.classList.add('d-none');
        }
    }

    function formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    // Event: Standard File Input Changed
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files[0]) {
                displayFilePreview(e.target.files[0]);
            }
        });
    }

    // Event: Mobile Camera Direct Capture
    if (cameraInput) {
        cameraInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files[0]) {
                // Sync to main fileInput
                fileInput.files = e.target.files;
                displayFilePreview(e.target.files[0]);
            }
        });
    }

    // Event: Remove Image Button
    if (removeImageBtn) {
        removeImageBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            resetImageSelection();
        });
    }

    // Drag and Drop Listeners
    if (dropZone) {
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.add('drag-over');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.remove('drag-over');
            }, false);
        });

        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files && files.length > 0) {
                fileInput.files = files;
                displayFilePreview(files[0]);
            }
        });
    }

    // Form Submit: AJAX /predict
    detectionForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!fileInput.files || fileInput.files.length === 0) {
            showQualityAlert("Please select or capture a crop-leaf photo first.");
            return;
        }

        const formData = new FormData(detectionForm);

        // Show loading overlay, hide form inputs
        detectionForm.classList.add('d-none');
        loadingOverlay.classList.remove('d-none');

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success && data.redirect_url) {
                // Smooth redirect to the resulting scan view
                window.location.href = data.redirect_url;
            } else {
                // Show error message
                detectionForm.classList.remove('d-none');
                loadingOverlay.classList.add('d-none');
                showQualityAlert(data.error || "Prediction failed. Please try again with a clearer photo.");
            }
        } catch (error) {
            detectionForm.classList.remove('d-none');
            loadingOverlay.classList.add('d-none');
            showQualityAlert("A network error occurred while connecting to the AI server. Please check your connection.");
        }
    });
}


/* ==========================================================================
   2. Farm Health Dashboard Charts (Chart.js)
   ========================================================================== */
function initDashboardCharts() {
    if (!window.DASHBOARD_DATA) return;

    const data = window.DASHBOARD_DATA;

    // 1. Health Ratio Doughnut Chart
    const ratioCtx = document.getElementById('healthRatioChart');
    if (ratioCtx && (data.healthy > 0 || data.diseased > 0 || data.uncertain > 0)) {
        new Chart(ratioCtx, {
            type: 'doughnut',
            data: {
                labels: ['Healthy Foliage', 'Possible Disease', 'Uncertain'],
                datasets: [{
                    data: [data.healthy, data.diseased, data.uncertain],
                    backgroundColor: ['#40916c', '#e63946', '#adb5bd'],
                    borderWidth: 2,
                    borderColor: '#ffffff',
                    hoverOffset: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { boxWidth: 12, font: { family: 'Inter', size: 12 } }
                    }
                },
                cutout: '70%'
            }
        });
    }

    // 2. Disease Distribution Bar Chart
    const distCtx = document.getElementById('diseaseDistributionChart');
    if (distCtx && data.distribution && Object.keys(data.distribution).length > 0) {
        const labels = Object.keys(data.distribution);
        const counts = Object.values(data.distribution);

        new Chart(distCtx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Scan Count',
                    data: counts,
                    backgroundColor: '#52b788',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0, font: { family: 'Inter' } }
                    },
                    x: {
                        ticks: { font: { family: 'Inter' } }
                    }
                }
            }
        });
    }

    // 3. Scan Activity Timeline Line Chart
    const actCtx = document.getElementById('activityTimelineChart');
    if (actCtx && data.activityDates && data.activityDates.length > 0) {
        new Chart(actCtx, {
            type: 'line',
            data: {
                labels: data.activityDates,
                datasets: [{
                    label: 'Daily Scans',
                    data: data.activityCounts,
                    borderColor: '#2d6a4f',
                    backgroundColor: 'rgba(64, 145, 108, 0.15)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.35,
                    pointRadius: 4,
                    pointBackgroundColor: '#2d6a4f'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0, font: { family: 'Inter' } }
                    },
                    x: {
                        ticks: { font: { family: 'Inter' } }
                    }
                }
            }
        });
    }
}


/* ==========================================================================
   3. Scan History Search & Deletion
   ========================================================================== */
function initHistoryFeatures() {
    // 1. Search Filter
    const searchInput = document.getElementById('historySearch');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            const rows = document.querySelectorAll('.scan-record-row');

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(query)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // 2. Scan Deletion Handler
    document.querySelectorAll('.delete-scan-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const scanId = btn.getAttribute('data-scan-id');
            if (!scanId) return;

            const confirmDelete = confirm(`Are you sure you want to permanently delete Scan #${scanId}?`);
            if (!confirmDelete) return;

            try {
                const response = await fetch(`/api/scan/${scanId}`, {
                    method: 'DELETE'
                });
                const result = await response.json();

                if (result.success) {
                    const row = document.getElementById(`scan-row-${scanId}`);
                    if (row) {
                        row.classList.add('table-danger');
                        setTimeout(() => {
                            row.remove();
                            // Check if empty
                            const remaining = document.querySelectorAll('.scan-record-row');
                            if (remaining.length === 0) {
                                window.location.reload();
                            }
                        }, 300);
                    }
                } else {
                    alert(result.error || "Failed to delete the scan.");
                }
            } catch (err) {
                alert("Error communicating with server during deletion.");
            }
        });
    });
}
