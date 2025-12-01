<?php
// 配置部分
// 注意：请在部署前修改此token为你的实际密码
$allowed_token = 'YOUR_DOWNLOAD_TOKEN_HERE'; // 设置你想要的密码
$files_directory = __DIR__ . '/files'; // 文件存放的目录（请提前创建）

// 获取参数
$token = isset($_GET['token']) ? $_GET['token'] : '';
$filename = isset($_GET['filename']) ? basename($_GET['filename']) : '';

if ($token !== $allowed_token) {
    header("HTTP/1.1 403 Forbidden");
    exit("Access denied: Invalid token.");
}

if (empty($filename)) {
    header("HTTP/1.1 400 Bad Request");
    exit("No file name provided.");
}

$file_path = $files_directory . DIRECTORY_SEPARATOR . $filename;

if (!file_exists($file_path)) {
    header("HTTP/1.1 404 Not Found");
    exit("File not found.");
}

// 提供文件下载
header('Content-Description: File Transfer');
header('Content-Type: application/octet-stream');
header('Content-Disposition: attachment; filename="' . basename($file_path) . '"');
header('Expires: 0');
header('Cache-Control: must-revalidate');
header('Pragma: public');
header('Content-Length: ' . filesize($file_path));
readfile($file_path);
exit;
?>
