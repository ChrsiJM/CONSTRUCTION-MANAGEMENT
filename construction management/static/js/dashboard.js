// Dashboard JavaScript for Kenyan Construction Cost Estimation System

$(document).ready(function() {
    // Initialize tooltips
    $('[data-toggle="tooltip"]').tooltip();
    
    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
    
    // Confirm delete actions
    $('.delete-confirm').click(function(e) {
        if(!confirm('Are you sure you want to delete this item?')) {
            e.preventDefault();
        }
    });
    
    // Dynamic floor area calculation
    $('#length, #width, #floors').on('input', function() {
        calculateFloorArea();
    });
    
    function calculateFloorArea() {
        const length = parseFloat($('#length').val()) || 0;
        const width = parseFloat($('#width').val()) || 0;
        const floors = parseFloat($('#floors').val()) || 1;
        
        const area = length * width * floors;
        $('#floorAreaPreview span').text(area.toFixed(1) + ' sqm');
    }
    
    // Building type info display
    $('#building_type').change(function() {
        const buildingType = $(this).val();
        if(buildingType) {
            showBuildingTypeInfo(buildingType);
        }
    });
    
    function showBuildingTypeInfo(type) {
        const buildingInfo = {
            'Bungalow': 'Single-story house, foundation depth: 1.0m, steel: D12, stones: 6x9',
            'Maisonette': 'Multi-story house, foundation depth: 1.2m, steel: D16, stones: 6x9',
            'Mansion': 'Large house, foundation depth: 1.5m, steel: D16, stones: 9x9',
            'Residential Flat': 'Apartment building, foundation depth: 1.2m, steel: D16, stones: 6x9',
            'Commercial Building': 'Business premises, foundation depth: 1.5m, steel: D20, stones: 9x9',
            'Bedsitter Units': 'Single rooms, foundation depth: 1.0m, steel: D12, stones: 6x9',
            'Rental Apartments': 'Multiple units, foundation depth: 1.2m, steel: D16, stones: 9x9',
            'Warehouse': 'Storage facility, foundation depth: 1.0m, steel: D16, stones: 9x9'
        };
        
        const info = buildingInfo[type] || 'Select a building type to see specifications';
        $('#buildingTypeInfo').html('<small class="text-info">' + info + '</small>');
    }
    
    // Currency formatter
    function formatCurrency(amount) {
        return 'KES ' + amount.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    }
    
    // Progress bar animation
    $('.progress-bar').each(function() {
        const width = $(this).data('width');
        $(this).css('width', width + '%');
    });
    
    // Chart initialization for comparison page
    if($('#costComparisonChart').length) {
        loadComparisonChart();
    }
    
    function loadComparisonChart() {
        const ctx = document.getElementById('costComparisonChart').getContext('2d');
        const projectId = $('#costComparisonChart').data('project-id');
        
        $.get('/api/project/' + projectId + '/costs', function(data) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.stages,
                    datasets: [{
                        label: 'Estimated Cost',
                        data: data.estimated,
                        backgroundColor: 'rgba(52, 152, 219, 0.8)',
                        borderColor: 'rgba(52, 152, 219, 1)',
                        borderWidth: 1
                    }, {
                        label: 'Actual Cost',
                        data: data.actual,
                        backgroundColor: 'rgba(231, 76, 60, 0.8)',
                        borderColor: 'rgba(231, 76, 60, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return 'KES ' + value.toLocaleString();
                                }
                            }
                        }
                    },
                    plugins: {
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return context.dataset.label + ': KES ' + context.raw.toLocaleString();
                                }
                            }
                        }
                    }
                }
            });
        });
    }
    
    // Form validation
    $('form').submit(function() {
        let isValid = true;
        
        $(this).find('[required]').each(function() {
            if(!$(this).val()) {
                $(this).addClass('is-invalid');
                isValid = false;
            } else {
                $(this).removeClass('is-invalid');
            }
        });
        
        return isValid;
    });
    
    // Print report
    $('#printReport').click(function() {
        window.print();
    });
    
    // Stage status update
    $('.stage-status').change(function() {
        const stageId = $(this).data('stage-id');
        const status = $(this).val();
        
        $.post('/update-stage-status', {
            stage_id: stageId,
            status: status
        }, function(response) {
            if(response.success) {
                showNotification('Status updated successfully', 'success');
            }
        });
    });
    
    // Notification system
    function showNotification(message, type) {
        const notification = $('<div class="alert alert-' + type + ' alert-dismissible fade show" role="alert">' +
            message +
            '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>' +
            '</div>');
        
        $('.container').prepend(notification);
        
        setTimeout(function() {
            notification.fadeOut('slow', function() {
                $(this).remove();
            });
        }, 5000);
    }
    
    // Export to CSV
    $('#exportCSV').click(function() {
        const table = $('#dataTable');
        const rows = table.find('tr');
        const csv = [];
        
        rows.each(function() {
            const row = [];
            $(this).find('td, th').each(function() {
                row.push('"' + $(this).text().replace(/"/g, '""') + '"');
            });
            csv.push(row.join(','));
        });
        
        const csvContent = csv.join('\n');
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'project_data.csv';
        a.click();
        window.URL.revokeObjectURL(url);
    });
    
    // Dark mode toggle (optional)
    $('#darkModeToggle').click(function() {
        $('body').toggleClass('dark-mode');
        const isDark = $('body').hasClass('dark-mode');
        localStorage.setItem('darkMode', isDark);
    });
    
    // Check for saved dark mode preference
    if(localStorage.getItem('darkMode') === 'true') {
        $('body').addClass('dark-mode');
    }
});

// Loading spinner
function showSpinner() {
    $('#spinner').show();
}

function hideSpinner() {
    $('#spinner').hide();
}

// Format numbers with commas
function numberWithCommas(x) {
    return x.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Calculate variance percentage
function calculateVariance(estimated, actual) {
    if(estimated === 0) return 0;
    return ((actual - estimated) / estimated * 100).toFixed(1);
}

// Get color based on variance
function getVarianceColor(variance) {
    if(variance > 0) return 'text-danger';
    if(variance < 0) return 'text-success';
    return 'text-muted';
}