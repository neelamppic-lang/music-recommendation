<audio id="player" controls style="width:100%; position:fixed; bottom:0;"></audio>

function playSong(url) {
    var player = document.getElementById("player");
    player.src = url;
    player.play();
}

let currentAudio = null;

function playSong(id){
    console.log("Clicked:", id);  // 👈 check karo console me

    if(currentAudio){
        currentAudio.pause();
    }

    currentAudio = document.getElementById("audio" + id);

    if(currentAudio){
        currentAudio.play().then(() => {
            console.log("Playing...");
        }).catch(error => {
            console.log("Error:", error);
        });
    } else {
        console.log("Audio not found!");
    }
}

function startVoice(text) {
    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = "en-IN";
    window.speechSynthesis.speak(speech);
}


function playSong(url) {
    let player = document.getElementById("player");
    player.src = url;
    player.play();
}
