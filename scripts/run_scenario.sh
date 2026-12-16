#!/bin/bash
set -e
NAME=$1
NB_IOT=$2
NB_AGV=$3
COUNT=${4:-100}
INTERVAL=${5:-0.5}
DIR=results/$NAME
mkdir -p $DIR/logs
DURATION=$(python3 -c "print(int($COUNT*$INTERVAL)+10)")
echo "== $NAME : $NB_IOT capteurs + $NB_AGV AGV, $COUNT messages =="
OUT_FILE=$DIR/received.csv DURATION=$DURATION python3 scripts/collector.py &
COLLECTOR=$!
sleep 2
(cd simulators && NB_IOT=$NB_IOT NB_AGV=$NB_AGV COUNT=$COUNT INTERVAL=$INTERVAL LOG_DIR=../$DIR/logs python3 load_generator.py)
wait $COLLECTOR
RECV_FILE=$DIR/received.csv LOG_DIR=$DIR/logs OUT_FILE=$DIR/kpis.csv python3 scripts/kpis.py
