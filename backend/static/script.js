function addToCart(productId) {
    fetch(`/add-to-cart/${productId}`)
        .then(response => response.text())
        .then(data => {
            console.log(data);
        });
}

function openAddressDrawer(event) {

    event.preventDefault();

    document.getElementById("addressDrawer").classList.add("open");

    document.getElementById("addressOverlay").style.display = "block";

}


function closeAddressDrawer() {

    document.getElementById("addressDrawer").classList.remove("open");

    document.getElementById("addressOverlay").style.display = "none";

}

function selectAddress(card) {
    card.querySelector(".select-address-form").submit();
}