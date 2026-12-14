cd /mnt/project-files/italian-expansion; sleep 2
cat /mnt/user-data/uploads/Downloads--boundary_bay_epubs/italian_expansion/CONTENTS.txt /mnt/user-data/uploads/Crusable--boundary_bay_epubs/italian_expansion/CONTENTS.txt CONTENTS.txt | awk -F'\t' '!s[$1]++' | sort > /home/user/cm.txt && cp /home/user/cm.txt CONTENTS.txt; wc -l CONTENTS.txt
