// Initialize Firebase JS SDK
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-app.js";
import { getAuth, signInWithEmailAndPassword, signInWithPopup, GoogleAuthProvider } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-auth.js";

const firebaseConfig = {
    apiKey: "AIzaSyDfaoD0fHryXomUS56Y-fkmdhDqlA9x9Kw",
    authDomain: "hospitaldatabase-a14a7.firebaseapp.com",
    projectId: "hospitaldatabase-a14a7",
    storageBucket: "hospitaldatabase-a14a7.firebasestorage.app",
    messagingSenderId: "1084828317522",
    appId: "1:1084828317522:web:e06c91a1930e950b386c8b",
    measurementId: "G-BL0LS4RS4F"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const provider = new GoogleAuthProvider();

async function sendTokenToBackend(user) {
    const idToken = await user.getIdToken(true);
    const response = await fetch('/auth/api/sessionLogin', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ idToken: idToken })
    });
    const result = await response.json();
    if (result.status === 'success') {
        window.location.href = result.redirect;
    } else {
        alert("Server failed to establish session: " + result.message);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            try {
                const userCredential = await signInWithEmailAndPassword(auth, email, password);
                await sendTokenToBackend(userCredential.user);
            } catch (error) {
                alert("Login Failed: " + error.message);
            }
        });
    }

    const googleBtn = document.getElementById('google-btn');
    if (googleBtn) {
        googleBtn.addEventListener('click', async () => {
            try {
                const userCredential = await signInWithPopup(auth, provider);
                await sendTokenToBackend(userCredential.user);
            } catch (error) {
                alert("Google Sign-In Failed: " + error.message);
            }
        });
    }
});
