

function appendMsg() {
    const msg = document.createElement("div", {class: "message", id: `some_id_here`, style:`color: blue; border-color: blue;`});
    msg.innerHTML = `<div id="some_id_here" style="color: blue; border-color: blue;" class="message">
                        <p class="username">RhinoRapscallion: </p>
                        <p class="message-text"><img class=small-emote src="https://static-cdn.jtvnw.net/emoticons/v2/emotesv2_dcd06b30a5c24f6eb871e8f5edbd44f7/animated/dark/3.0"></p>
                    </div>`;

    document.getElementById("message-container").appendChild(msg);
}

const socket = io()

socket.on("connect", () => {
    console.log("connected to socket")
})

socket.on("overlay_chat_msg", (message) => {
    console.log(message)
    const msg = document.createElement("div");
    msg.setAttribute("class", "message");
    msg.setAttribute("id", message.message_id);
    msg.setAttribute("style", `color: ${message.color}; border-color: ${message.color}; background-color: ${message.highlighted ? "#ffea00" : "#ffffff"}`);

    const user = document.createElement("div")
    user.setAttribute("class", "username");

    for (const url_index in message.badges) {
        const badge = document.createElement('img')
        badge.setAttribute("class", "small-emote badge")
        badge.setAttribute("src", message.badges[url_index])
        user.appendChild(badge)

    }

    user.appendChild(document.createTextNode(message.user))

    const msg_body = document.createElement("div")
    msg_body.setAttribute("class", "message-text")

    for (const fragment of message.fragments) {
        console.log(fragment)
        if (fragment.type == "text" || fragment.type == "mention") {
            msg_body.appendChild(document.createTextNode(fragment.text))
        }

        if (fragment.type == "emote") {
            const emote = document.createElement('img')
            emote.setAttribute("class", "small-emote")
            emote.setAttribute("src", fragment.emote)
            msg_body.appendChild(emote)
        }
    }

    msg.appendChild(user)
    msg.appendChild(msg_body)

    document.getElementById("message-container").appendChild(msg);
})