const styles = getComputedStyle(document.documentElement);
const bluePrimary = styles.getPropertyValue("--blue-primary").trim();
const blueHover = styles.getPropertyValue("--blue-hover").trim();
const blueSoft = styles.getPropertyValue("--blue-soft").trim();
const textSecondery = styles.getPropertyValue("--text-secondary").trim();
const textInverse = styles.getPropertyValue("--text-inverse").trim();


const sections = ["landing", "products", "constraints", "solve"];
const deviceCards = document.querySelectorAll(".products .device");

function checkLocked(section) {
    if (sections.indexOf(section) <= 0) return true;
    const prev = document.getElementById(sections[sections.indexOf(section) - 1]);
    return prev && !prev.classList.contains("locked");
}


const start = document.querySelector(".landing button");

gsap.from(".landing .container > h1, .landing .container > p", {
    x: -20,
    autoAlpha: 0,
    duration: 0.7,
    stagger: 0.15,
    ease: "power2.out"
});

const navList = document.querySelectorAll("nav ul li");

navList.forEach((li) => {
    const target = li.querySelector("a") || li;
    const text = new SplitType(target, { types: "words, chars" });

    li.addEventListener("mouseenter", () => {
        if (li.classList.contains("locked")) return;

        gsap.to(li, {
            backgroundColor: blueHover,
            color: textInverse,
            duration: 0.25,
            overwrite: "auto"
        });

        gsap.fromTo(text.chars,
            {
                x: -4,
                y: 6,
                autoAlpha: 0.6,
            },
            {
                x: 0,
                y: 0,
                autoAlpha: 1,
                stagger: 0.015,
                duration: 0.25,
                ease: "power2.out",
                overwrite: "auto"
            }
        );
    });

    li.addEventListener("mouseleave", () => {
        if (li.classList.contains("locked") || li.classList.contains("active")) return;

        gsap.to(li, {
            backgroundColor: "transparent",
            color: textSecondery,
            duration: 0.25,
            overwrite: "auto"
        });
    });

    li.addEventListener("click", (e) => {
        e.preventDefault();
        const sectionId = target.getAttribute("href")?.replace("#", "");
        if (sectionId && checkLocked(sectionId)) {
            window.location.hash = sectionId;
        }
    });
});

const steps = document.querySelectorAll(".landing .steps > div");
const products = document.querySelectorAll(".products .data");

gsap.from([steps, ".landing button"], {
    y: 24,
    autoAlpha: 0,
    duration: 0.8,
    stagger: 0.12,
    ease: "power2.out"
});




steps.forEach((card) => {
    const innerItems = card.children; // Title, subtitle, and paragraph inside the box

    card.addEventListener("mouseenter", () => {
        gsap.to(card, {
            borderColor: bluePrimary,
            backgroundColor: blueSoft,
            duration: 0.25,
            overwrite: "auto"
        });

        gsap.fromTo(innerItems,
            {
                y: 20,
                autoAlpha: 0.5
            },
            {
                y: 0,
                autoAlpha: 1,
                duration: 0.5,
                stagger: 0.04,
                ease: "power2.out",
                overwrite: "auto"
            }
        );
    });

    card.addEventListener("mouseleave", () => {
        gsap.to(card, {
            borderColor: "transparent",
            backgroundColor: blueSoft,
            duration: 0.25,
            overwrite: "auto"
        });
    });
});

const selected = [];

deviceCards.forEach((card) => {
    const selectButton = card.querySelector(".select-device");
    selectButton.addEventListener("click", () => {
        const isSelected = selectButton.getAttribute("aria-pressed") === "true";
        selectButton.setAttribute("aria-pressed", String(!isSelected));
        selectButton.textContent = isSelected ? "Select" : "Selected";
        card.classList.toggle("selected", !isSelected);
        if (card.classList.contains("selected")) {
            selected.push({
                id: card.getAttribute("id"),
                name: card.dataset.name,
            })
        }
        else {
            const idx = selected.findIndex((item) => item.id === card.getAttribute("id"));
            if (idx !== -1) selected.splice(idx, 1);
        }

        localStorage.setItem("selectedProducts", JSON.stringify(selected));
        document.getElementById("products").classList.toggle("locked", selected.length === 0);
        navList.forEach((li) => {
            const sectionId = li.querySelector("a")?.getAttribute("href")?.replace("#", "");
            if (!sectionId) return;
            li.classList.toggle("locked", !checkLocked(sectionId));
        });
    });
});

const saved = localStorage.getItem("selectedProducts");

if (saved) {
    const s = JSON.parse(saved);
    s.forEach((item) => {
        selected.push(item); // Keep your selected array synced on reload
        deviceCards.forEach((p) => {
            if (p.id === item.id) {
                p.classList.add("selected");
                const btn = p.querySelector(".select-device");
                btn.setAttribute("aria-pressed", "true");
                btn.textContent = "Selected";
            }
        });
    });
    document.getElementById("products").classList.toggle("locked", selected.length === 0);
}

const solveBtn = document.querySelector(".solveBtn");


solveBtn.addEventListener("click", async () => {
    const res = await fetch("/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            method: localStorage.getItem("method"),
            products: selected.map((p) => p.id),
            profits,
            constraints: resources
        })
    });
    const data = await res.json();
    if (res.ok && data) {
        localStorage.setItem("solution", JSON.stringify(data));
        document.getElementById("constraints").classList.remove("locked");
        window.location.hash = "solve";
    }
    else if (data?.error) {
        showPopup(data.error || "Can't be Solved");
    }
});


function updateSolveButton() {
    const constraints = JSON.parse(localStorage.getItem("constraints")) || [];
    const method = localStorage.getItem("method");

    const allFilled = constraints.every(
        (c) => c.limit !== "" && Object.keys(c.coeffs || {}).length > 0
    );

    const isReady = allFilled > 0 && Boolean(method);
    if (isReady) {
        solveBtn.style.display = "block";
    }
    else {
        solveBtn.style.display = "none";
    }
}

updateSolveButton();


const resources = JSON.parse(localStorage.getItem("constraints")) || [];
let profits = JSON.parse(localStorage.getItem("profits")) || {};


const constraints = document.querySelector(".constraints .container");
const table = document.querySelector(".table");
const methods = constraints.querySelectorAll(".methods button");
const add = constraints.querySelector(".add");
const text = constraints.querySelector("input");
function fillConstraints() {
    const devices = constraints.querySelector(".details span");
    devices.innerHTML = `Devices: ${selected.length}`;
    const row1 = constraints.querySelector(".table ul:first-of-type");
    row1.style.gridTemplateColumns = `repeat(${selected.length + 3},1fr)`;
    row1.innerHTML = `<li></li>`;
    for (let [idx, i] of selected.entries()) {
        row1.innerHTML += `
        <li>${i.name} (x<sub>${idx + 1}</sub>)</li>
    `;
    }

    row1.innerHTML += `
    <li>Sign</li>
    <li>Available</li>
    `;
    const row2 = constraints.querySelector(".table ul:nth-of-type(2)");
    row2.style.gridTemplateColumns = `repeat(${selected.length + 3},1fr)`;
    row2.innerHTML = `<li>Profit (maximization)</li>`;
    for (let j = 0; j < selected.length; ++j) {
        const product = selected[j].id; // <-- added .id
        row2.innerHTML += `<input type="number" class="profit-input" data-product="${product}" value="${profits[product] ?? ""}">`;
    }
    const table = document.querySelector(".table");
    table.querySelectorAll(".resource-row").forEach((row) => row.remove());

    if (resources) {
        for (let [idx, i] of resources.entries()) {
            const r = document.createElement("ul");
            r.className = "resource-row";
            r.style.gridTemplateColumns = `repeat(${selected.length + 3}, 1fr) 25px`;
            r.innerHTML = `<li>${i.name}</li>`;

            for (let j = 0; j < selected.length; ++j) {
                const product = selected[j].id;
                const val = i.coeffs?.[product] ?? "";
                r.innerHTML += `<input type="number" class="coeff-input" data-index="${idx}" data-product="${product}" value="${val}">`;
            }
            const sign = i.sign ?? "<=";
            const limit = i.limit ?? "";
            r.innerHTML += `
            <select class="sign-select" data-index="${idx}">
                <option value="<=" ${sign === "<=" ? "selected" : ""}>&le;</option>
                <option value=">=" ${sign === ">=" ? "selected" : ""}>&ge;</option>
                <option value="=" ${sign === "=" ? "selected" : ""}>=</option>
            </select>
            <input type="number" class="limit-input" data-index="${idx}" value="${limit}">
            <button type="button" class="delete-res" data-index="${idx}">&times;</button>
        `;
            table.appendChild(r);
        }
    }
}
updateSolveButton();

const savedMethod = localStorage.getItem("method");

methods.forEach((b) => {
    // Restore active state on page load
    if (savedMethod && b.textContent.trim() === savedMethod) {
        b.classList.add("active");
    }

    b.addEventListener("click", () => {
        const wasActive = b.classList.contains("active");

        methods.forEach((m) => m.classList.remove("active"));

        if (!wasActive) {
            b.classList.add("active");
            localStorage.setItem("method", b.textContent.trim());
            if (b.textContent === "Simplex") {
                let valid = true;
                resources.forEach((r) => {
                    if (r.sign === ">=") {
                        r.sign = "<=";
                        valid = false;
                    }
                })
                if (!valid) {
                    localStorage.setItem("constraints", JSON.stringify(resources));
                    showPopup("Simplex only supports <= constraints. Signs reset to <=.");
                }
                fillConstraints();
            }
        } else {
            localStorage.removeItem("method");
        }

        updateSolveButton();
    });
});


table.addEventListener("input", (e) => {
    if (e.target.classList.contains("profit-input")) {
        profits[e.target.dataset.product] = e.target.value;
        localStorage.setItem("profits", JSON.stringify(profits));
        return;
    }
    const idx = e.target.dataset.index;
    if (idx === undefined) return;

    if (e.target.classList.contains("coeff-input")) {
        const product = e.target.dataset.product;
        resources[idx].coeffs ??= {};
        resources[idx].coeffs[product] = e.target.value;
    } else if (e.target.classList.contains("limit-input")) {
        resources[idx].limit = e.target.value;
    }

    localStorage.setItem("constraints", JSON.stringify(resources));
    updateSolveButton();
});

table.addEventListener("change", (e) => {
    if (!e.target.classList.contains("sign-select")) return;
    if (localStorage.getItem("method") === "Simplex" && e.target.value === ">=") {
        e.target.value = "<=";
        showPopup("Simplex only supports <= constraints. Use Big M or II Phase.");
        return;
    }
    resources[e.target.dataset.index].sign = e.target.value;
    localStorage.setItem("constraints", JSON.stringify(resources));
    updateSolveButton();
});

table.addEventListener("click", (e) => {
    const btn = e.target.closest(".delete-res");
    if (!btn) return;

    const index = Number(btn.dataset.index);
    resources.splice(index, 1);
    localStorage.setItem("constraints", JSON.stringify(resources));
    updateSolveButton();
    fillConstraints();
});



let popupTimer;

function showPopup(message) {
    let popup = document.querySelector(".popup");
    if (!popup) {
        popup = document.createElement("div");
        popup.className = "popup";
        document.body.appendChild(popup);
    }

    popup.textContent = message;
    popup.classList.add("show");

    clearTimeout(popupTimer);
    popupTimer = setTimeout(() => popup.classList.remove("show"), 2000);
}

function addResource() {
    if (resources.length >= 6) {
        showPopup("Maximum of 6 constraints reached.");
        return;
    }
    const name = text.value.trim();
    if (!name) return;

    resources.push({
        name,
        coeffs: {},
        sign: "<=",
        limit: ""
    });

    localStorage.setItem("constraints", JSON.stringify(resources));
    updateSolveButton();
    text.value = "";
    fillConstraints();
}


function submitResource() {
    if (!text.value.trim()) {
        add.classList.remove("active");
        return;
    }
    addResource();
    text.value = "";
    add.classList.remove("active");
}

add.addEventListener("click", () => {
    if (add.classList.contains("active")) {
        submitResource();
        return;
    }

    if (resources.length >= 6) {
        showPopup("Maximum of 6 constraints reached.");
        return;
    }
    add.classList.add("active");
    setTimeout(() => {
        text.focus();
    }, 50);
});

text.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.keyCode === 13) {
        e.preventDefault();
        submitResource();
    }
});

function fillSolve() {
    const sol = JSON.parse(localStorage.getItem("solution"));
    const solCont = document.querySelector(".solve .container");
    if (!sol || !solCont) return;
    if (sol.status === "unbounded") {
        solCont.innerHTML = `
        <h1>${localStorage.getItem("method")} Solution</h1>
        <div class="ans"><h3>Unbounded Solution</h3></div>
    `;
        return;
    }

    if (sol.status === "infeasible") {
        solCont.innerHTML = `
            <h1>${localStorage.getItem("method")} Solution</h1>
            <div class="ans"><h3>Infeasible Solution</h3></div>
        `;
        return;
    }

    const method = localStorage.getItem("method");
    const isTwoPhase = method === "II Phase";
    const totalIters = isTwoPhase
        ? sol.phase1.length + sol.phase2.length
        : sol.steps.length;

    solCont.innerHTML =
        `
        <h1>${method} Solution</h1>
        <p>It takes ${totalIters} iterations</p>
    `;
    let numSlacks = 0;
    let numArtfs = 0;
    const enters = [];

    if (method === "Big M" || isTwoPhase) {
        resources.forEach((r) => {
            if (r.sign === "<=") {
                numSlacks++;
                enters.push(`s${numSlacks}`);
            } else if (r.sign === ">=") {
                numSlacks++;
                numArtfs++;
                enters.push(`a${numArtfs}`);
            } else {
                numArtfs++;
                enters.push(`a${numArtfs}`);
            }
        });
    } else {
        numSlacks = sol.steps[0].before.length;
        for (let s = 0; s < numSlacks; s++) {
            enters.push(`s${s + 1}`);
        }
    }

    const phases = isTwoPhase ? [sol.phase1, sol.phase2] : [sol.steps];

    for (let [phIdx, stepsList] of phases.entries()) {
        sol.steps = stepsList;
        if (isTwoPhase) {
            solCont.innerHTML += `<h2>Phase ${phIdx + 1}</h2>`;
        }
        const zLabel = (isTwoPhase && phIdx === 0) ? "W" : "Z";
        const artCount = (isTwoPhase && phIdx === 1) ? 0 : numArtfs;

        for (let [idx, i] of sol.steps.entries()) {
            const table = document.createElement("div");
            table.className = isTwoPhase ? `table phase-${phIdx + 1}` : "table";
            const numCols = i.table[0].length + 1;

            const header = document.createElement("ul");
            header.style.gridTemplateColumns = `repeat(${numCols + 1}, 1fr)`;
            header.innerHTML = `<li>Basic</li>`;
            for (let [pIdx, p] of selected.entries()) {
                header.innerHTML += `<li>${p.name} (x<sub>${pIdx + 1}</sub>)</li>`;
            }
            for (let s = 0; s < numSlacks; ++s) {
                header.innerHTML += `<li>s<sub>${s + 1}</sub></li>`;
            }
            for (let a = 0; a < artCount; ++a) {
                header.innerHTML += `<li>a<sub>${a + 1}</sub></li>`;
            }
            header.innerHTML +=
                `
                <li>RHS</li>
                <li>Ratio</li>
            `;
            table.appendChild(header);
            for (let [rIdx, row] of i.before.entries()) {
                const r = document.createElement("ul");
                const pivotRow = rIdx === i.pivot_row;
                r.className = pivotRow ? "row pivot-row" : "row";
                r.style.gridTemplateColumns = `repeat(${numCols + 1}, 1fr)`;
                r.innerHTML = `<li>${enters[rIdx]}</li>`;

                for (let j = 0; j < row.length; ++j) {
                    const isPivot = rIdx === i.pivot_row && j === i.pivot_col;
                    const isPivotRow = rIdx === i.pivot_row;
                    const isPivotCol = j === i.pivot_col;
                    let cls = "";
                    if (isPivot) cls = "pivot-cell";
                    else if (isPivotRow) cls = "pivot-row";
                    else if (isPivotCol) {
                        cls = "pivot-col";
                        if (rIdx === 0) cls += " top";
                    }
                    r.innerHTML +=
                        `
                    <li class="${cls}">${Number(row[j].toFixed(2))}</li>
                    `;
                }
                const ratio = i.ratios[rIdx] === null ? "-" : Number(i.ratios[rIdx].toFixed(2));
                r.innerHTML += `<li>${ratio}</li>`;

                table.appendChild(r);
            }

            const zRow1 = document.createElement("ul");
            zRow1.className = "z-row";
            zRow1.style.gridTemplateColumns = `repeat(${numCols + 1}, 1fr)`;
            zRow1.innerHTML = `<li>${zLabel}</li>`;

            for (let j = 0; j < i.before_z.length; ++j) {
                const cls = j === i.pivot_col ? "pivot-col bottom" : "";
                zRow1.innerHTML += `<li class="${cls}">${Number(i.before_z[j].toFixed(2))}</li>`;
            }
            zRow1.innerHTML += `<li>-</li>`;
            table.appendChild(zRow1);
            const divider = document.createElement("div");
            divider.className = "step-break";
            divider.innerHTML = `<hr><h4>After Pivot</h4>`;
            table.appendChild(divider);

            const colName = header.children[i.pivot_col + 1].textContent;
            enters[i.pivot_row] = colName;

            for (let [rIdx, row] of i.table.entries()) {
                const r = document.createElement("ul");
                r.className = "row";
                r.style.gridTemplateColumns = `repeat(${numCols + 1}, 1fr)`;
                r.innerHTML = `<li>${enters[rIdx]}</li>`;

                for (let j = 0; j < row.length; ++j) {
                    r.innerHTML += `<li>${Number(row[j].toFixed(2))}</li>`;
                }
                const ratio = i.ratios[rIdx] === null ? "-" : Number(i.ratios[rIdx].toFixed(2));
                r.innerHTML += `<li>${ratio}</li>`;

                table.appendChild(r);
            }

            const zRow = document.createElement("ul");
            zRow.className = "z-row";
            zRow.style.gridTemplateColumns = `repeat(${numCols + 1}, 1fr)`;
            zRow.innerHTML = `<li>${zLabel}</li>`;

            for (let j = 0; j < i.z.length; ++j) {
                zRow.innerHTML += `<li>${Number(i.z[j].toFixed(2))}</li>`;
            }
            zRow.innerHTML += `<li>-</li>`;

            table.appendChild(zRow);
            solCont.appendChild(table);
        }

        if (isTwoPhase) {
            const pText = phIdx === 0 ? "Phase 1 (Minimize W)" : "Phase 2 (Maximize Z)";
            solCont.innerHTML += `<h2 class="phase-title phase-${phIdx + 1}">${pText}</h2>`;
        }
    }
    const ans = document.createElement("div");
    ans.classList.add("ans");
    ans.innerHTML = `
    <h3>Answers</h3>
    <span>Maximum Profit =${Number(sol.z[sol.z.length - 1].toFixed(2))}</span>
`;

    for (let [rIdx, name] of enters.entries()) {
        const row = sol.table[rIdx];
        const span = document.createElement("span");
        span.innerHTML = `
        ${name} = ${Number(row[row.length - 1].toFixed(2))}
    `;
        ans.appendChild(span);
    }

    solCont.appendChild(ans);

    const targets = [...solCont.querySelectorAll(".table"), ans].filter(Boolean);

    gsap.set(targets, { opacity: 0, y: 20 });

    const tl = gsap.timeline({ delay: 0.2 });

    targets.forEach((el) => {
        tl.to(el, {
            opacity: 1,
            y: 0,
            duration: 0.4,
            ease: "power2.out",
            clearProps: "transform",
            onStart: () => {
                el.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        });

        const pivot = el.querySelector(".pivot-cell");
        if (pivot) {
            tl.from(
                pivot,
                { scale: 0.8, duration: 0.3, ease: "back.out(1.7)" },
                "-=0.15"
            );
        }

        // Pause briefly before scrolling to the next table
        tl.to({}, { duration: 0.45 });
    });

}


function renderSections(hash) {
    const target = hash.replace("#", "") || "landing";
    if (!checkLocked(target)) {
        window.location.hash = "products";
        return;
    }

    if (target === "constraints") {
        fillConstraints();
    }

    if (target === "solve") {
        document.querySelector(".solve").hidden = false;
        fillSolve();
        ScrollTrigger.refresh();
    }

    const divs = document.querySelectorAll(".page");
    divs.forEach((div) => {
        if (div.id === target) {
            div.hidden = false;
            if (target === "products") {
                gsap.set(".products .device", { y: 20, autoAlpha: 0 });
            }
            const tl = gsap.timeline();
            tl.fromTo(div,
                { y: 20, autoAlpha: 0 },
                { y: 0, autoAlpha: 1, duration: 0.35, ease: "power2.out" }
            );

            if (target === "products") {
                tl.to(".products .device",
                    {
                        y: 0,
                        autoAlpha: 1,
                        duration: 0.35,
                        stagger: 0.07,
                        ease: "power2.out",
                        clearProps: "transform"
                    },
                    "-=0.15"
                );
            }
        } else {
            div.hidden = true;
        }
    });

    navList.forEach((li) => {
        const sectionId = li.querySelector("a")?.getAttribute("href")?.replace("#", "");
        if (!sectionId) return;

        gsap.set(li, { clearProps: "backgroundColor,color" });
        li.classList.toggle("active", sectionId === target);
        li.classList.toggle("locked", !checkLocked(sectionId));
    });
};

start.addEventListener("click", () => {
    window.location.hash = "products";
});

window.addEventListener("hashchange", () => {
    renderSections(window.location.hash);
});

window.addEventListener("DOMContentLoaded", () => {
    renderSections(window.location.hash);
});
