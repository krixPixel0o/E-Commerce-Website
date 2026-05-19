// ================= HERO BUTTON ANIMATION =================

const heroButton = document.querySelector(".hero button");

if(heroButton){

    heroButton.addEventListener("mouseover", () => {

        heroButton.style.transform = "scale(1.1)";
        heroButton.style.boxShadow = "0px 0px 20px gold";

    });

    heroButton.addEventListener("mouseout", () => {

        heroButton.style.transform = "scale(1)";
        heroButton.style.boxShadow = "none";

    });

}



// ================= PRODUCT CARD ANIMATION =================

const productCards = document.querySelectorAll(".product-card");

productCards.forEach((card) => {

    card.addEventListener("mouseenter", () => {

        card.style.transform = "translateY(-15px) scale(1.03)";
        card.style.boxShadow = "0px 0px 25px gold";

    });

    card.addEventListener("mouseleave", () => {

        card.style.transform = "translateY(0px)";
        card.style.boxShadow = "0px 0px 15px rgba(0,0,0,0.5)";

    });

});



// ================= NAVBAR SCROLL EFFECT =================

window.addEventListener("scroll", () => {

    const navbar = document.querySelector("nav");

    if(window.scrollY > 50){

        navbar.style.backgroundColor = "#000814";
        navbar.style.boxShadow = "0px 4px 15px rgba(0,0,0,0.7)";

    }

    else{

        navbar.style.backgroundColor = "#0b1437";
        navbar.style.boxShadow = "none";

    }

});



// ================= FADE-IN ANIMATION =================

const fadeElements = document.querySelectorAll(
    ".hero, .products, .product-card"
);

const observer = new IntersectionObserver((entries) => {

    entries.forEach((entry) => {

        if(entry.isIntersecting){

            entry.target.classList.add("show");

        }

    });

});

fadeElements.forEach((element) => {

    element.classList.add("hidden");

    observer.observe(element);

});



// ================= BUTTON CLICK EFFECT =================

const buttons = document.querySelectorAll("button");

buttons.forEach((button) => {

    button.addEventListener("click", () => {

        button.style.transform = "scale(0.9)";

        setTimeout(() => {

            button.style.transform = "scale(1)";

        }, 150);

    });

});