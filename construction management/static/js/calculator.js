// Simple calculator functions for the construction estimator
// Group 12 Project - May 2024

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    if (tooltips.length > 0) {
        tooltips.forEach(t => new bootstrap.Tooltip(t));
    }
    
    // Auto-calculate floor area preview
    const lengthInput = document.querySelector('input[name="length"]');
    const widthInput = document.querySelector('input[name="width"]');
    const areaPreview = document.getElementById('areaPreview');
    
    if (lengthInput && widthInput && areaPreview) {
        function updateAreaPreview() {
            const length = parseFloat(lengthInput.value) || 0;
            const width = parseFloat(widthInput.value) || 0;
            areaPreview.textContent = (length * width).toFixed(1) + ' m²';
        }
        
        lengthInput.addEventListener('input', updateAreaPreview);
        widthInput.addEventListener('input', updateAreaPreview);
    }
    
    // Format currency inputs
    const currencyInputs = document.querySelectorAll('.currency-input');
    currencyInputs.forEach(input => {
        input.addEventListener('blur', function() {
            let value = parseFloat(this.value) || 0;
            this.value = value.toFixed(2);
        });
    });
    
    // Confirm delete actions
    const deleteButtons = document.querySelectorAll('.confirm-delete');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item?')) {
                e.preventDefault();
            }
        });
    });
    
    // Simple calculation for material totals
    const materialRows = document.querySelectorAll('.material-row');
    materialRows.forEach(row => {
        const quantity = row.querySelector('.material-quantity');
        const price = row.querySelector('.material-price');
        const total = row.querySelector('.material-total');
        
        if (quantity && price && total) {
            function updateTotal() {
                const q = parseFloat(quantity.value) || 0;
                const p = parseFloat(price.value) || 0;
                total.textContent = 'KES ' + (q * p).toFixed(2);
            }
            
            quantity.addEventListener('input', updateTotal);
            price.addEventListener('input', updateTotal);
        }
    });
});

// Helper function to calculate number of lorry loads
function calculateLorryLoads(tons, capacity = 7) {
    return Math.ceil(tons / capacity);
}

// Helper function to format Kenyan currency
function formatKES(amount) {
    return 'KES ' + amount.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

// Building type descriptions
const buildingTypes = {
    'Bungalow': 'Single family house, ground floor only',
    'Maisonette': 'Duplex apartment, two floors within one unit',
    'Residential Flat': 'Multi-unit apartment building',
    'Mansion': 'Large luxury home with premium finishes',
    'Townhouse': 'Row house with shared walls',
    'Commercial': 'Shop, office, or retail space'
};

// Material prices (May 2024)
const materialPrices = {
    'stones_6x9': 28,
    'stones_9x9': 35,
    'cement': 740,
    'sand_lorry': 25000,
    'ballast_lorry': 32000,
    'steel_d12': 750,
    'steel_d16': 1350,
    'roofing_g26': 650,
    'roofing_g28': 550,
    'timber_2x2': 280,
    'timber_2x3': 380,
    'tiles': 950,
    'paint_bucket': 4200
};

console.log('Construction Calculator loaded - Group 12 Project');