document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector("form");
  
    form.addEventListener("submit", (e) => {
      const name = form.name.value.trim();
      const email = form.email.value.trim();
      const message = form.message.value.trim();
      const phone = form.phone.value.trim();
      const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      const phonePattern = /^[0-9+\-\s]{7,15}$/;
  
      let errors = [];
  
      if (name === "") {
        errors.push("Name is required.");
      }
  
      if (!emailPattern.test(email)) {
        errors.push("A valid email is required.");
      }
  
      if (phone && !phonePattern.test(phone)) {
        errors.push("Enter a valid phone number.");
      }
  
      if (message.length < 10) {
        errors.push("Message must be at least 10 characters.");
      }
  
      if (errors.length > 0) {
        e.preventDefault();
        alert(errors.join("\n"));
      }
    });
  });

  

//   <script>

// alert({{ message | tojson }}); 

setTimeout(() => {
document.querySelectorAll('.alert').forEach(el => el.classList.remove('show'));
}, 3000); // 3 seconds
// </script>
