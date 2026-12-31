using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Backrooms
{
    /// <summary>The inventory (Tab): click an item and press Q, or drag it out of the window, to drop it. Dragging onto a slot moves it.</summary>
    public partial class GameUI
    {
        VisualElement bag, ghostItem; readonly VisualElement[] bagSlot = new VisualElement[Inventory.Size], bagIcon = new VisualElement[Inventory.Size]; Label bagName, bagHint; int bagSel = -1, dragFrom = -1; Vector2 dragStart; bool dragging;
        public bool BagOpen => bag != null && bag.panel != null;

        /// <summary>A short message only this player sees.</summary>
        public void Note(string text) => Toast(text, 2);

        public void OpenBag()
        {
            var me = PlayerAvatar.Local; if (!me || me.Life != Life.Alive) return; bagSel = dragFrom = -1; dragging = false; if (me.Control && me.InHand != ItemType.None) bagSel = me.Control.selected;
            OpenModal("bag", b =>
            {
                bag = b; Tx(b, Loc.T("INVENTAR", "INVENTORY"), "bagtitle vcr"); Tx(b, Loc.T("In der Hand  1 - 4", "In reach  1 - 4"), "bagsub"); var hot = El(b, "bagrow"); Tx(b, Loc.T("Tasche", "Bag"), "bagsub"); var rest = El(b, "bagrow");
                for (int i = 0; i < Inventory.Size; i++)
                {
                    int k = i; var s = bagSlot[i] = El(i < Inventory.Hot ? hot : rest, "slot bagslot"); s.pickingMode = PickingMode.Position; bagIcon[i] = El(s, "icon"); if (i < Inventory.Hot) Tx(s, (i + 1).ToString(), "slotnum vcr");
                    s.RegisterCallback<PointerDownEvent>(e => { if (e.button != 0 || Item(k) == ItemType.None) return; if (bagSel != k) Sfx.Play2D("ui_hover", .5f); bagSel = dragFrom = k; dragStart = e.position; dragging = false; s.CapturePointer(e.pointerId); e.StopPropagation(); });
                    s.RegisterCallback<PointerMoveEvent>(e => { if (dragFrom != k || !s.HasPointerCapture(e.pointerId)) return; if (!dragging && ((Vector2)e.position - dragStart).magnitude > 8) { dragging = true; ghostItem.style.backgroundImage = new StyleBackground(Icon(Item(k))); Show(ghostItem, true); } if (dragging) MoveGhost(e.position); });
                    s.RegisterCallback<PointerUpEvent>(e => { if (dragFrom != k) return; bool was = dragging; EndDrag(); if (s.HasPointerCapture(e.pointerId)) s.ReleasePointer(e.pointerId); if (was) Release(k, e.position); });
                    s.RegisterCallback<PointerCaptureOutEvent>(_ => EndDrag());
                }
                bagName = Tx(b, "", "bagname head"); bagHint = Tx(b, "", "baghint"); Tx(b, Loc.T("Q oder aus dem Fenster ziehen: fallen lassen", "Q or drag out of the window: drop"), "bagkeys"); Bt(b, Loc.T("Schließen  [Tab]", "Close  [Tab]"), CloseModal, "item back");
            });
            ghostItem = El(modal, "ghostitem"); Show(ghostItem, false); Sfx.Play2D("jump_cloth", .4f);
        }
        static ItemType Item(int i) => PlayerAvatar.Local ? PlayerAvatar.Local.Inv.Value[i] : ItemType.None;
        void EndDrag() { dragFrom = -1; dragging = false; if (ghostItem != null) Show(ghostItem, false); }
        void MoveGhost(Vector2 p) { var l = modal.WorldToLocal(p); ghostItem.style.left = l.x - 42; ghostItem.style.top = l.y - 42; }

        void Release(int from, Vector2 at)
        {
            for (int i = 0; i < Inventory.Size; i++) if (bagSlot[i].worldBound.Contains(at)) { if (i != from) { PlayerAvatar.Local.SwapRpc(from, i); bagSel = i; Sfx.Play2D("ui_click", .4f); } return; }
            if (!bag.worldBound.Contains(at)) DropFrom(from);
        }
        /// <summary>Lets an item fall to the floor right in front of the player.</summary>
        public void DropFrom(int slot)
        {
            var me = PlayerAvatar.Local; if (!me || slot < 0 || Item(slot) == ItemType.None) return; var d = me.LookDir; d.y = 0; if (d.sqrMagnitude < .01f) d = me.transform.forward; me.DropRpc(slot, d, 1.1f); if (bagSel == slot) bagSel = -1;
        }

        /// <summary>Drawn width of a sample in every font, for the start tests: must be the same in every run.</summary>
        public string FontWidths() { string s = ""; foreach (var f in new[] { UiFonts.Body, UiFonts.Head, UiFonts.Mono, UiFonts.Vcr }) { var l = new Label { enableRichText = false }; l.style.unityFontDefinition = f; l.style.fontSize = 20; l.style.position = Position.Absolute; l.style.visibility = Visibility.Hidden; root.Add(l); widthProbe.Add(l); } if (widthProbe.Count > 4) for (int i = 0; i < 4; i++) s += widthProbe[i].MeasureTextSize("LEBEN Verstand 100", 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x.ToString("0") + "/"; while (widthProbe.Count > 4) { widthProbe[4].RemoveFromHierarchy(); widthProbe.RemoveAt(4); } return s; }
        readonly List<Label> widthProbe = new();

        void BagFrame(PlayerAvatar me)
        {
            if (!BagOpen) return; if (me.Life != Life.Alive || D.Phase is not (Phase.Playing or Phase.Lobby)) { CloseModal(); return; } var kb = Keyboard.current; if (kb != null && kb.qKey.wasPressedThisFrame && !dragging) DropFrom(bagSel);
            for (int i = 0; i < Inventory.Size; i++) { var t = Item(i); var tx = t == ItemType.None ? null : Icon(t); bagIcon[i].style.backgroundImage = tx ? new StyleBackground(tx) : new StyleBackground(StyleKeyword.None); bagIcon[i].style.opacity = dragging && i == dragFrom ? .3f : 1; bagSlot[i].EnableInClassList("sel", i == bagSel && t != ItemType.None); }
            var s = bagSel >= 0 ? Item(bagSel) : ItemType.None; bagName.text = s == ItemType.None ? Loc.T("Nichts ausgewählt", "Nothing selected") : Items.Name(s); bagHint.text = s == ItemType.None ? Loc.T("Klick einen Gegenstand an.", "Click an item.") : Items.Hint(s) + (Items.Usable(s) ? bagSel < Inventory.Hot ? Loc.T("  ·  in der Hand mit Linksklick", "  ·  left click while in hand") : Loc.T("  ·  zum Benutzen auf 1-4 ziehen", "  ·  drag to 1-4 to use it") : "");
        }
    }
}
