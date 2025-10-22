function runScript() {
  const mode = document.getElementById("modeSelect").value;
  fetch(`/run-script?mode=${mode}`)
    .then(res => res.json())
    .then(data => {
      document.getElementById("output").textContent = data.output;
    });
}

