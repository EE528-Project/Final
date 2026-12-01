# X89: sky130hd platform PDN with the macro grids extended for the OpenRAM macro (power pins on met3):
# met4 straps over the macro and met3-met4 connections.
set_voltage_domain -name {CORE} -power {VDD} -ground {VSS}
define_pdn_grid -name {grid} -voltage_domains {CORE} -pins {met5}
add_pdn_stripe -grid {grid} -layer {met1} -width {0.48} -pitch {5.44} -offset {0} -followpins
add_pdn_stripe -grid {grid} -layer {met4} -width {1.600} -pitch {27.140} -offset {13.570}
add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset {13.600}
add_pdn_connect -grid {grid} -layers {met1 met4}
add_pdn_connect -grid {grid} -layers {met4 met5}
foreach {g o} {CORE_macro_grid_1 {R0 R180 MX MY} CORE_macro_grid_2 {R90 R270 MXR90 MYR90}} {
    define_pdn_grid -name $g -voltage_domains {CORE} -macro -orient $o -halo {2.0 2.0 2.0 2.0} -default -grid_over_boundary
    add_pdn_stripe -grid $g -layer {met4} -width {1.600} -pitch {13.570} -offset {6.785}
    add_pdn_connect -grid $g -layers {met3 met4}
    add_pdn_connect -grid $g -layers {met4 met5}
}
