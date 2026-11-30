import uproot

with uproot.open("test_generic.root") as f:
    tree = f["ntp"]
    print("Entries:", tree.num_entries)
    print("Branches:", tree.keys())

    data = tree.arrays(["B_pdg", "Bother_pdg", "Bother_nfinal", "Bother_final_pdg"], library="np")

    for i in range(tree.num_entries):
        print(f"Event {i}: B={data['B_pdg'][i]}, other B={data['Bother_pdg'][i]}, final particles={data['Bother_nfinal'][i]}, PDGs={data['Bother_final_pdg'][i]}")
