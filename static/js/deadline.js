document.addEventListener('DOMContentLoaded', function() {
  function getCookie(name){ const m=document.cookie.match(new RegExp('(^|; )'+name+'=([^;]+)')); return m?decodeURIComponent(m[2]):''; }

  const checkBtn = document.getElementById('check-deadlines-btn');
  if (checkBtn) {
    checkBtn.addEventListener('click', function() {
      checkBtn.disabled = true;
      checkBtn.textContent = 'Checking…';
      fetch('/tickets/check-deadlines/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': getCookie('csrftoken'),
          'X-Requested-With': 'XMLHttpRequest'
        }
      }).then(r=>r.json()).then(data=>{
        alert(`Flagged ${data.flagged_count} tickets. Total overdue: ${data.total_overdue}`);
        location.reload();
      }).catch(()=> alert('Failed to check deadlines')).finally(()=> { checkBtn.disabled=false; checkBtn.textContent='Check Deadlines'; });
    });
  }

  // start / complete buttons (delegated)
  document.body.addEventListener('click', function(e){
    const el = e.target.closest('[data-ticket-action]');
    if (!el) return;
    const action = el.getAttribute('data-ticket-action');
    const ticketId = el.getAttribute('data-ticket-id');
    if (!ticketId) return;
    el.disabled = true;
    fetch(`/tickets/${ticketId}/${action}/`, {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCookie('csrftoken'),
        'X-Requested-With': 'XMLHttpRequest'
      }
    }).then(r=>r.json()).then(data=>{
      if (data.success) {
        location.reload();
      } else {
        alert('Action failed');
      }
    }).catch(()=> alert('Request failed')).finally(()=> el.disabled=false);
  });
});