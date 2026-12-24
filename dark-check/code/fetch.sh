#!/bin/bash
# fetch.sh OUTDIR ID...  : public Gaia DR4 epoch astrometry, one request at a time
O=$1; shift
for id in "$@"; do
  mkdir -p $O/$id; [ -s $O/$id/EPOCH_ASTROMETRY.csv ] && continue
  for try in 1 2 3; do
    code=$(curl -s -m 90 -w '%{http_code}' -G https://gea.esac.esa.int/data-server/data --data-urlencode "ID=Gaia DR4 $id" \
      -d RETRIEVAL_TYPE=EPOCH_ASTROMETRY -d "RELEASE=Gaia+DR4" -d DATA_STRUCTURE=DATAMODEL_STANDARD \
      -d FORMAT=csv -d USE_ZIP_ALWAYS=true -o $O/$id/e.zip)
    unzip -p $O/$id/e.zip "*EPOCH_ASTROMETRY*.csv" > $O/$id/EPOCH_ASTROMETRY.csv 2>/dev/null
    echo "$id try $try http $code rows $(wc -l < $O/$id/EPOCH_ASTROMETRY.csv)"
    [ -s $O/$id/EPOCH_ASTROMETRY.csv ] && break; sleep $((20*try))
  done; sleep 1
done
