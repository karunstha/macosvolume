
let debounce = null;

function updateTrack(volume) {
  const track = document.getElementById("trackActive");
  const height = (volume / 100) * 320;
  track.style.height = height + "px";
}

async function fetchState() {
  const params = token ? "?token=" + encodeURIComponent(token) : "";
  const res = await fetch("/state" + params);
  const status = document.getElementById("status");

  if (!res.ok) {
    status.innerText = "Auth error / Server error";
    return;
  }

  const data = await res.json();
  document.getElementById("slider").value = data.volume;
  updateTrack(data.volume);
  renderStatus(data.volume, data.muted);
}

function renderStatus(volume, muted) {
  const status = document.getElementById("status");
  const icon = document.getElementById("icon");
  
  if (muted) {
    icon.innerText = "🔇";
    status.innerHTML = `<span class="muted">Muted</span>`;
  } else if (volume === 0) {
    icon.innerText = "🔈";
    status.innerText = `Volume: ${volume}%`;
  } else if (volume < 50) {
    icon.innerText = "🔉";
    status.innerText = `Volume: ${volume}%`;
  } else {
    icon.innerText = "🔊";
    status.innerText = `Volume: ${volume}%`;
  }
}

async function sendVolume(level) {
  const params = new URLSearchParams();
  params.append("level", level);
  if (token) params.append("token", token);
  await fetch("/volume?" + params.toString(), { method: "POST" });
  fetchState();
}

document.getElementById("slider").addEventListener("input", (e) => {
  const level = e.target.value;
  updateTrack(level);
  renderStatus(level, false);
});

document.getElementById("slider").addEventListener("change", (e) => {
  const level = e.target.value;
  sendVolume(level);
});

async function setMute(muted) {
  const params = new URLSearchParams();
  params.append("muted", muted ? "true" : "false");
  if (token) params.append("token", token);
  await fetch("/mute?" + params.toString(), { method: "POST" });
  fetchState();
}

fetchState();
