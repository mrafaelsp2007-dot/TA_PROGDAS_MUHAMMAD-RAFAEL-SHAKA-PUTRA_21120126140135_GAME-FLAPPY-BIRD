<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Program Stack PHP</title>
    <style>
        .stack-container {
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            margin-top: 10px;
        }
        .stack-box {
            width: 150px;
            height: 50px;
            border: 2px solid black;
            text-align: center;
            line-height: 50px;
            margin-bottom: 5px;
        }
        .stack-box-empty {
            background-color: white;
        }
        .stack-box-filled {
            background-color: lightgray;
        }
        button {
            margin-right: 10px;
        }
    </style>
</head>
<body>
<h1>Program Stack PHP Modul 7 Kel 35</h1>
<form method="POST">
    <button type="submit" name="push" value="push">
        Tambahkan Nilai
    </button>
    <button type="submit" name="pop" value="pop">
        Hapus Nilai
    </button>
    <input type="text" name="value" placeholder="Nilai untuk Ditambahkan" />
</form>

<div class="stack-container">
    <h2>Stack:</h2>
    <?php
    session_start();
    if (!isset($_SESSION['stack'])) {
        $_SESSION['stack'] = [];
    }
    $maxSize = 10;

    if (isset($_POST['push']) && !empty($_POST['value'])) {
        if (count($_SESSION['stack']) < $maxSize) {
            array_push($_SESSION['stack'], $_POST['value']);
        } else {
            echo "<p>Stack penuh! Tidak dapat menambahkan lebih banyak nilai.</p>";
        }
    }

    if (isset($_POST['pop'])) {
        if (!empty($_SESSION['stack'])) {
            array_pop($_SESSION['stack']);
        } else {
            echo "<p>Stack kosong! Tidak ada nilai yang dapat dihapus.</p>";
        }
    }

    for ($i = $maxSize - 1; $i >= 0; $i--) {
        if ($i < count($_SESSION['stack'])) {
            $value = $_SESSION['stack'][$i];
            echo "<div class='stack-box stack-box-filled'>{$value}</div>";
        } else {
            echo "<div class='stack-box stack-box-empty'></div>";
        }
    }
    ?>
</div>
</body>
</html>
