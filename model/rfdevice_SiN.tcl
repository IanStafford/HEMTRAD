# Same HEMT as rfdevice.tcl, but every HighK region (the passivation above the gate nitride: around the T-gate
# head and between the head and the field plate) is Nitride instead: SiN-only passivation (eps_r 6.3 vs HighK 35).
# Same mesh lines and geometry.
#
# Since 2026-12-03 (clean-up stage 3d, kb/workflow/cleanup-plan.md) this file is a thin wrapper: it sets the
# rfdevice.tcl lever passMat to Nitride and sources rfdevice.tcl from this file's own folder (model/ in the repo,
# the task folder in a sweep), so deviceDeck=rfdevice_SiN.tcl in params files, the deck check of saved stress
# states and the SLURM templates (which copy both decks) work as before. Before that it was a full copy of
# rfdevice.tcl with those three region lines changed; the mesh and the pre-irradiation curves are byte-identical.
#
# passMat is always Nitride here: a caller that set passMat to anything else gets an error, so a run labelled
# deviceDeck=rfdevice_SiN.tcl cannot build the HighK deck.
if {[info exists passMat] && $passMat ne "Nitride"} {
    error "rfdevice_SiN.tcl: passMat is '$passMat'; this deck is passMat Nitride (use rfdevice.tcl for HighK)"
}
set passMat Nitride
source [file join [file dirname [info script]] rfdevice.tcl]
