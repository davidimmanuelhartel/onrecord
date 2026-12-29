const localInbox = false;
function submitView() {
  show(`<label>COMMUNITY · PILOT</label><h2>Suggest a statement</h2><p>Provide the original words and where to find them. Every suggestion needs review. ${localInbox ? "Saved to this local server only." : "This standalone page exports a JSON file. Nothing is sent online."}</p>
<form id=tip><select name=person aria-label="Speaker">${ids.map((k) => '<option value="' + k + '">' + names(k) + "</option>").join("") + [...new Set([...newSpeakers, ...Object.values(speakers)])].map((name) => "<option>" + name + "</option>").join("")}</select>
<input name=date aria-label="Statement date" type=date required max="${new Date().toISOString().slice(0, 10)}">
<input name=url type=url required pattern="https://.+" maxlength=1500 placeholder="Original source · https://" aria-label="Source URL">
<input name=locator required maxlength=200 placeholder="Timestamp, page or paragraph" aria-label="Source location">
<select name="kind" aria-label="Statement type"><option>Forecast</option><option>Fact</option><option>Promise</option><option>Plan</option><option>Other</option></select>
<textarea name=quote required minlength=15 maxlength=1800 placeholder="Exact quotation in its original language" aria-label="Quotation"></textarea>
<button class=pill>${localInbox ? "Send for review" : "Download suggestion"}</button> <output id=notice></output></form>`);
  tip.onsubmit = async (e) => {
    e.preventDefault();
    let x = Object.fromEntries(new FormData(e.target)),
      msg = document.getElementById("notice");
    try {
      let url = new URL(x.url);
      if (
        url.protocol !== "https:" ||
        url.username ||
        !x.locator.trim() ||
        x.quote.trim().length < 15
      )
        throw Error();
      let body = JSON.stringify(x, null, 2);
      if (!localInbox) {
        let a = document.createElement("a");
        a.href = URL.createObjectURL(
          new Blob([body], { type: "application/json" }),
        );
        a.download = "statement.json";
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 2000);
        msg.textContent = "Exported locally.";
        return;
      }
      let r = await fetch("/tips", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
      });
      if (!r.ok) throw Error();
      let result = await r.json();
      msg.textContent =
        (result.duplicate ? "Already in review · " : "Queued for review · ") +
        result.id;
    } catch {
      msg.textContent = "Could not save. Check the source, date and quotation.";
    }
  };
}
