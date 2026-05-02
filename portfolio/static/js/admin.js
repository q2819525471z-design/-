// ═══════════════════════════════════════════
// Cos Photography Portfolio - Admin JS
// ═══════════════════════════════════════════

document.addEventListener("DOMContentLoaded", () => {
    initImagePreviews();
    initPricingRows();
});

// ── Image preview for file inputs ──
function initImagePreviews() {
    // Cover preview
    const coverInput = document.getElementById("cover");
    const coverPreview = document.getElementById("coverPreview");
    if (coverInput && coverPreview) {
        coverInput.addEventListener("change", () => {
            coverPreview.innerHTML = "";
            if (coverInput.files.length) {
                const img = document.createElement("img");
                img.src = URL.createObjectURL(coverInput.files[0]);
                img.style.maxWidth = "200px";
                img.style.borderRadius = "8px";
                img.style.marginTop = "0.5rem";
                coverPreview.appendChild(img);
            }
        });
    }

    // Multi-file preview for works
    const worksInput = document.getElementById("works");
    const worksPreview = document.getElementById("worksPreview");
    if (worksInput && worksPreview) {
        worksInput.addEventListener("change", () => {
            worksPreview.innerHTML = "";
            Array.from(worksInput.files).forEach(file => {
                const img = document.createElement("img");
                img.src = URL.createObjectURL(file);
                img.alt = file.name;
                worksPreview.appendChild(img);
            });
        });
    }
}

// ── Dynamic pricing rows ──
function initPricingRows() {
    const addBtn = document.getElementById("addPricingRow");
    const table = document.getElementById("pricingTable");
    if (!addBtn || !table) return;

    addBtn.addEventListener("click", () => {
        const row = document.createElement("div");
        row.className = "pricing-row";
        row.innerHTML = `
            <div class="form-row">
                <div class="form-group">
                    <label>类型</label>
                    <input type="text" name="pricing_type" placeholder="Cos正片">
                </div>
                <div class="form-group form-group-sm">
                    <label>价格</label>
                    <input type="text" name="pricing_price" placeholder="800">
                </div>
                <div class="form-group form-group-sm">
                    <label>单位</label>
                    <input type="text" name="pricing_unit" value="套">
                </div>
            </div>
            <div class="form-group">
                <label>包含项（一行一个）</label>
                <textarea name="pricing_includes" rows="3" placeholder="精修 20 张&#10;底片全送&#10;1 个场景"></textarea>
            </div>
            <button type="button" class="btn btn-sm btn-danger-text remove-pricing-row">删除此项</button>
        `;
        table.appendChild(row);

        row.querySelector(".remove-pricing-row").addEventListener("click", () => {
            row.remove();
        });
    });

    // Bind existing remove buttons
    table.querySelectorAll(".remove-pricing-row").forEach(btn => {
        btn.addEventListener("click", () => {
            btn.closest(".pricing-row").remove();
        });
    });
}
