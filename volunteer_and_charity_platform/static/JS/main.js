// Auto hide flash messages
document.addEventListener('DOMContentLoaded', function() {
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function(message) {
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.remove();
            }, 500);
        }, 3000);
    });
});

$(document).ready(function() {
    // Handle tab switching in authentication
    $('.tab-btn').click(function() {
        var tab = $(this).data('tab');
        $('.tab-btn').removeClass('active');
        $(this).addClass('active');
        $('.auth-form').removeClass('active');
        $('#' + tab + '-tab').addClass('active');
    });
    
    // Handle tab switching in my events
    $('.events-tab-btn').click(function() {
        var tab = $(this).data('tab');
        $('.events-tab-btn').removeClass('active');
        $(this).addClass('active');
        $('.events-tab').removeClass('active');
        $('#' + tab + '-tab').addClass('active');
    });
    
    // Handle date validation in event creation
    $('#start_datetime').change(function() {
        var start = new Date($(this).val());
        var end = new Date($('#end_datetime').val());
        
        if (end && start >= end) {
            alert('Start date must be before end date');
            $(this).val('');
        }
    });
    
    $('#end_datetime').change(function() {
        var start = new Date($('#start_datetime').val());
        var end = new Date($(this).val());
        
        if (start && end <= start) {
            alert('End date must be after start date');
            $(this).val('');
        }
    });
    
    // Handle max volunteers validation
    $('#max_volunteers').keyup(function() {
        if ($(this).val() && isNaN($(this).val())) {
            alert('Please enter a valid number');
            $(this).val('');
        }
    });
});