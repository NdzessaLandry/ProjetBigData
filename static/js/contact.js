function validate() {
    var prenom = document.getElementById('surname').value.trim();
    var nom = document.getElementById('nom').value.trim();
    var societe = document.getElementById('societe').value.trim();
    var fonction = document.getElementById('fonction').value.trim();
    var email = document.getElementById('email').value.trim();
    var tel = document.getElementById('phone').value.trim();
    var msg = document.getElementById('message').value.trim();

    var verification_nbre = /\d/;
    if (prenom === "" || verification_nbre.test(prenom)) {
        document.getElementById('errorsurname').innerHTML = "Veuillez entrer un prénom valide";
        document.getElementById('surname').focus();
        return false;
    } else {
        document.getElementById('errorsurname').innerHTML = "";
    }

    if (nom === "" || verification_nbre.test(nom)) {
        document.getElementById('errorname').innerHTML = "Veuillez entrer un nom valide";
        document.getElementById('nom').focus();
        return false;
    } else {
        document.getElementById('errorname').innerHTML = "";
    }

    if (email === "") {
        document.getElementById('erroremail').innerHTML = "Veuillez entrer un email valide";
        document.getElementById('email').focus();
        return false;
    } else {
        document.getElementById('erroremail').innerHTML = "";
    }

    if (tel === "") {
        document.getElementById('errorphone').innerHTML = "Veuillez entrer un numéro valide (chiffres uniquement)";
        document.getElementById('phone').focus();
        return false;
    } else {
        document.getElementById('errorphone').innerHTML = "";
    }

    if (msg === "") {
        document.getElementById('errormsg').innerHTML = "Veuillez entrer un message";
        document.getElementById('message').focus();
        return false;
    } else {
        document.getElementById('errormsg').innerHTML = "";
    }

    return true;
}

document.getElementById('contact-form').addEventListener('submit', function(event) {
    event.preventDefault();

    if (!validate()) {
        return;
    }

    var formData = {
        surname: document.getElementById('surname').value.trim(),
        name: document.getElementById('nom').value.trim(),
        fonction: document.getElementById('fonction').value.trim(),
        societe: document.getElementById('societe').value.trim(),
        email: document.getElementById('email').value.trim(),
        phone: document.getElementById('phone').value.trim(),
        message: document.getElementById('message').value.trim()
    };

    fetch('https://dape.onrender.com/api/contact', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData),
    })
    .then(response => {
        if (!response.ok) throw new Error('Erreur serveur ' + response.status);
        return response.json();
    })
    .then(data => {
        if (data.success) {
            alert(data.message || 'Votre message a été envoyé avec succès!');
            document.getElementById('contact-form').reset();
        } else {
            alert(data.message || 'Une erreur est survenue.');
        }
    })
    .catch(error => {
        alert('Une erreur est survenue, veuillez réessayer.');
        console.error('Erreur:', error);
    });
});
