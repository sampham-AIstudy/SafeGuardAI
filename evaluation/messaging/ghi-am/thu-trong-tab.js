// Run in the console of a fresh fictional chat on loopback.
// Replace the test tab's input without sending messages or opening a physical microphone.
(async () => {
  if (!["127.0.0.1", "localhost"].includes(location.hostname) ||
      !document.querySelector("#mic") || rec) throw Error("An idle Lab chat window is required.");
  const devices = navigator.mediaDevices;
  const original = Object.getOwnPropertyDescriptor(devices, "getUserMedia");
  const context = new AudioContext();
  const tone = context.createOscillator();
  const gain = context.createGain();
  tone.connect(gain);
  tone.start();
  const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
  async function until(check) {
    for (let i = 0; i < 100; i++) {
      if (check()) return;
      await wait(100);
    }
    throw Error("Timed out waiting for recording state");
  }
  const results = [];
  try {
    await context.resume();
    for (const amplitude of [0, 0.2]) {
      gain.gain.value = amplitude;
      const dest = context.createMediaStreamDestination();
      gain.connect(dest);
      devices.getUserMedia = async () => dest.stream;
      document.querySelector("#mic").click();
      await until(() => rec?.stage === "dang_thu");
      await wait(17000);
      const meter = document.querySelector("#recorder meter").value;
      const track = dest.stream.getAudioTracks()[0];
      document.querySelector("#recorder .primary").click();
      await until(() => ["loi", "nghe_lai"].includes(rec?.stage));
      const result = { amplitude, meter, message: rec.text || rec.diagnostic };
      if (track.readyState !== "ended") throw Error("Recording stream still open");
      if (!amplitude) {
        if (meter !== 0 || !rec.text?.includes("im lặng") || rec.blob) throw Error("Silent recording passed the check");
      } else {
        if (meter <= 0 || rec.stage !== "nghe_lai") throw Error("Test signal missing");
        const pcm = await context.decodeAudioData(await rec.blob.arrayBuffer());
        const samples = pcm.getChannelData(0);
        result.peak = samples.reduce((peak, x) => Math.max(peak, Math.abs(x)), 0);
        if (result.peak < 0.1) throw Error("Signal missing from file");
        if (pcm.duration < 16 || pcm.duration > 19) throw Error("Unexpected duration");
        result.seconds = pcm.duration;
      }
      results.push(result);
      cancelRecording();
      gain.disconnect(dest);
    }
    return results;
  } finally {
    cancelRecording();
    if (original) Object.defineProperty(devices, "getUserMedia", original);
    else delete devices.getUserMedia;
    tone.stop();
    await context.close();
  }
})()
