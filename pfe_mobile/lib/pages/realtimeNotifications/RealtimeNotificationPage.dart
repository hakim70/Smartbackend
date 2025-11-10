import 'package:flutter/material.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../../card/notificationCard.dart';
import '../../helper/constants.dart';
import '../notificationDetails/notificationDetails.dart';
import 'dart:convert';

class RealTimeNotificationPage extends StatefulWidget {
  const RealTimeNotificationPage({super.key});

  @override
  _RealTimeNotificationPageState createState() => _RealTimeNotificationPageState();
}

class _RealTimeNotificationPageState extends State<RealTimeNotificationPage> {
  late WebSocketChannel channel;
  final List<Map<String, dynamic>> _notifications = [];

  @override
  void initState() {
    super.initState();
    channel = WebSocketChannel.connect(Uri.parse('$api_ws_url/get_realtime_notifications'));

    channel.stream.listen((message) {
      try {
        final Map<String, dynamic> notificationData = jsonDecode(message);
        if (notificationData.containsKey('detection_date') &&
            notificationData.containsKey('confidence') &&
            notificationData.containsKey('label') &&
            notificationData.containsKey('image_path')) {
          setState(() {
            _notifications.insert(0, notificationData);
          });
        } else {
          print('Received incomplete notification data: $notificationData');
        }
      } catch (e) {
        print('Error decoding WebSocket message: $e');
        print('Received message: $message');
      }
    }, onError: (error) {
      print('WebSocket error: $error');
    }, onDone: () {
      print('WebSocket connection closed');
    });
  }

  @override
  void dispose() {
    channel.sink.close();
    super.dispose();
  }

  void _handleNotificationTap(Map<String, dynamic> notification) async {
    final String imageRelativePath = notification['image_path'] ?? '';
    String fullImageUrl = '';

    if (imageRelativePath.isNotEmpty) {
      final baseUri = Uri.parse(api_url);
      final imageUri = baseUri.resolve('get_image/$imageRelativePath'); // Construct the API endpoint for fetching the image
      fullImageUrl = imageUri.toString();

      // Pre-cache the image
      try {
        final imageProvider = CachedNetworkImageProvider(fullImageUrl);
        await precacheImage(imageProvider, context);
        print('Image pre-cached successfully for: $fullImageUrl');
      } catch (e) {
        print('Error pre-caching image: $e for URL: $fullImageUrl');
      }
    }

    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => NotificationDetails(
          detection_date: notification['detection_date'] ?? 'N/A',
          confidence: (notification['confidence'] as num?)?.toDouble() ?? 0.0,
          label: notification['label'] ?? 'Notification',
          image_path: fullImageUrl, // Pass the full image URL for display
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white70,
      appBar: AppBar(
        title: const Text('Real-time Notifications'),
        backgroundColor: Color.fromRGBO(20,20,20,3),
      ),
      body: _notifications.isEmpty
          ? const Center(child: Text('No new notifications yet.'))
          : ListView.builder(
        itemCount: _notifications.length,
        itemBuilder: (context, index) {
          final notification = _notifications[index];
          return GestureDetector(
            onTap: () => _handleNotificationTap(notification),
            child: NotificationCard(
              detection_date: notification['detection_date'] ?? 'N/A',
              confidence: (notification['confidence'] as num?)?.toDouble() ?? 0.0,
              label: notification['label'] ?? 'Notification',
            ),
          );
        },
      ),
    );
  }
}