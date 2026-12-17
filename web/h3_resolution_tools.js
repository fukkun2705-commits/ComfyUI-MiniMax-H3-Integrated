import { app } from "../../scripts/app.js";

// LiteGraph's standard execution modes: ALWAYS=0, BYPASS=4.
const ON = 0, OFF = 4;
const SWITCH = "H3RTXVSRModeSwitch", CALC = "H3ResolutionCalculatorLauncher";
const isType = (node, type) => node?.comfyClass === type || node?.type === type;

function targets(node) {
    const graph = node.graph;
    const spec = node.properties?.h3RTXTargets;
    if (!graph || !spec || !Number.isInteger(spec.vsr) || !Number.isInteger(spec.scale)) return null;
    const vsr = graph.getNodeById(spec.vsr), scale = graph.getNodeById(spec.scale);
    // Fail closed if this node is pasted into an unrelated graph.
    if (!isType(vsr, "RTXVideoSuperResolution") || !isType(scale, "FloatConstant") ||
        vsr.title !== "RTX VSR — Clip1 Final Frames" || scale.title !== "ComfyUI_Nvidia_VFX_Nodes") return null;
    return [vsr, scale];
}
function status(node) {
    const pair = targets(node);
    if (!pair) return "UNAVAILABLE";
    if (pair.every(n => n.mode === ON)) return "ON";
    if (pair.every(n => n.mode === OFF)) return "OFF";
    return "MIXED";
}
function refresh(node) {
    const widget = node.widgets?.find(w => w.h3RTXButton);
    if (!widget) return;
    const s = status(node);
    const label = s === "ON" ? "RTX VSR: ON → OFF" : s === "OFF" ? "RTX VSR: OFF → ON" : s === "MIXED" ? "RTX VSR: MIXED → OFF" : "RTX VSR: target unavailable";
    if (widget.name !== label) widget.name = label;
}
function toggle(node) {
    const pair = targets(node);
    if (!pair) { window.alert("RTX VSR nodes not found. Use the supplied V2 workflow."); refresh(node); return; }
    const next = status(node) === "OFF" ? ON : OFF;
    const graph = node.graph;
    graph.beforeChange?.();
    for (const target of pair) {
        target.mode = next;
        target.setDirtyCanvas?.(true, true);
    }
    graph.afterChange?.();
    graph.change?.();
    refresh(node);
    graph.setDirtyCanvas?.(true, true);
    app.canvas?.setDirty?.(true, true);
}
function install(node) {
    if (isType(node, CALC)) {
        if (node.widgets?.some(w => w.h3CalculatorButton)) return;
        const w = node.addWidget("button", "Open Resolution Calculator", null, () => {
            const url = new URL("./calculator.html", import.meta.url);
            window.open(url.href, "_blank", "noopener,noreferrer");
        }, { serialize: false });
        w.h3CalculatorButton = true;
        w.serialize = false;
    } else if (isType(node, SWITCH)) {
        if (node.widgets?.some(w => w.h3RTXButton)) return;
        const w = node.addWidget("button", "RTX VSR ON / OFF", null, () => toggle(node), { serialize: false });
        w.h3RTXButton = true;
        w.serialize = false;
        refresh(node);
        // Only this new node's draw hook is extended; no external-node hooks.
        const original = node.onDrawBackground;
        node.onDrawBackground = function (...args) {
            const result = original?.apply(this, args);
            refresh(this);
            return result;
        };
    }
}
app.registerExtension({
    name: "Toshi.H3.ResolutionTools.V1",
    nodeCreated(node) { install(node); },
    loadedGraphNode(node) { install(node); if (isType(node, SWITCH)) refresh(node); },
    afterConfigureGraph() {
        for (const node of app.graph?._nodes ?? []) if (isType(node, SWITCH)) refresh(node);
        app.canvas?.setDirty?.(true, true);
    },
});
