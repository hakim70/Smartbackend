import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';

class NotificationDetails extends StatelessWidget {
  final String detection_date;
  final double confidence;
  final String label;
  final String image_path;

  const NotificationDetails({
    super.key,
    required this.detection_date,
    required this.confidence,
    required this.label,
    required this.image_path,
  });

  @override
  Widget build(BuildContext context) {
    final String confidencePercentage =
        '${(confidence * 100).toStringAsFixed(1)}%';

    return Scaffold(
      backgroundColor: Colors.white70,
      appBar: AppBar(
        title: const Text('Detection Details'),
        backgroundColor: const Color.fromRGBO(20, 20, 20, 2),
        elevation: 1.0,
        iconTheme: IconThemeData(color: Colors.grey.shade700),
        titleTextStyle: Theme.of(context).textTheme.titleLarge?.copyWith(
          color: Colors.grey.shade800,
          fontWeight: FontWeight.w500,
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Center(
              child: Container(
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(8.0),
                  boxShadow: [
                    BoxShadow(
                      color: Colors.grey.shade300,
                      spreadRadius: 2,
                      blurRadius: 5,
                      offset: const Offset(0, 2),
                    ),
                  ],
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(8.0),
                  child: CachedNetworkImage(
                    imageUrl: image_path,
                    placeholder: (context, url) =>
                    const Center(child: CircularProgressIndicator()),
                    errorWidget: (context, url, error) => const Center(
                        child: Icon(Icons.broken_image_outlined,
                            size: 48.0, color: Colors.grey)),

                    // Make image fill a larger portion of the width, and set a max height.
                    width: MediaQuery.of(context).size.width * 0.9, // 80% of screen width
                    height: MediaQuery.of(context).size.height * 0.5, // 40% of screen height
                    fit: BoxFit.fill,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 24.0),
            Text(
              label,
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.w600,
                color: Colors.grey.shade900,
              ),
            ),
            const SizedBox(height: 16.0),
            Row(
              children: [
                const Icon(Icons.calendar_today_outlined,
                    color: Colors.grey, size: 20.0),
                const SizedBox(width: 8.0),
                Text(
                  detection_date,
                  style: Theme.of(context)
                      .textTheme
                      .bodyLarge
                      ?.copyWith(color: Colors.grey.shade700),
                ),
              ],
            ),
            const SizedBox(height: 12.0),
            Row(
              children: [
                const Icon(Icons.verified_outlined,
                    color: Colors.grey, size: 20.0),
                const SizedBox(width: 8.0),
                Text(
                  'Confidence: $confidencePercentage',
                  style: Theme.of(context)
                      .textTheme
                      .bodyLarge
                      ?.copyWith(color: Colors.grey.shade700),
                ),
              ],
            ),
            const SizedBox(height: 24.0),
            // You can add more details here if needed
          ],
        ),
      ),
    );
  }
}
