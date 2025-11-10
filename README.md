# smart-safe-vision-microservices

This is the version of Smart Safe Vision project using microservice-based architecture composed of 3 microservices:

1. reader_ms: is the reader splitter microservice, that connects to video streams, splits then to frames then, a kafka producer subscribes to a topic and adds the frames to the corresponding kafka topic.
2. processor_ms: is the processor microservices, that subscribes to the available kafka topics to consume the frames in those topics and run a fire detection opération using yoloV8 model then, a kafka producer adds the detection results to the corresponding kafka topic.
3. consuming_ms: is supposed to be the front end microservices that gets the detection results using a kafka consumer then showcases those results. for now it just shows the detection results and it will be a complete UI that shows the cameras and frames along with detection details.

!! Requires Kafka installation with zookeeper to run the porject !!
