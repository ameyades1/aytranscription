<?php
/**
 * Plugin Name: AY Site Style
 * Description: Gives the Astra site the GitHub blog's colours, fonts and styling (tools/template/blog.css). Changes no Astra setting and adds no element: deactivate it and the site looks exactly as before.
 * Version: 1.0.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * Author: Site Admin
 * License: GPL-2.0-or-later
 */

if (!defined('ABSPATH')) exit;

class AY_Site_Style {
    const VERSION = '1.0.0';

    /** The GitHub blog's colours (tools/template/blog.css :root). */
    const COLORS = [
        'ink' => '#2b2520', 'ink-strong' => '#3a2a1a', 'muted' => '#6f6253', 'brown' => '#6b3d22',
        'brown-deep' => '#2e2118', 'accent' => '#7a4a1c', 'gold' => '#c0975a', 'sun' => '#f2c230',
        'rule' => '#e9dcc8', 'panel' => '#faf5ec', 'paper' => '#fffdf9',
    ];

    public function __construct() {
        // after Astra's stylesheet and its inline palette, before Additional CSS (wp_head 101)
        add_action('wp_enqueue_scripts', [$this, 'enqueue'], 20);
        add_action('enqueue_block_editor_assets', [$this, 'enqueue_editor']);
    }

    public function enqueue() {
        $url = plugin_dir_url(__FILE__);
        $ver = self::VERSION . '.' . filemtime(__DIR__ . '/style.css'); // a changed file is fetched again
        wp_enqueue_style('ay-site-style-fonts', $url . 'fonts.css', [], self::VERSION);
        $deps = wp_style_is('astra-theme-css', 'registered') ? ['astra-theme-css'] : [];
        wp_enqueue_style('ay-site-style', $url . 'style.css', array_merge($deps, ['ay-site-style-fonts']), $ver);
        wp_add_inline_style('ay-site-style', $this->variables());
        wp_dequeue_style('astra-google-fonts'); // Astra's own fonts are all replaced; don't download them
    }

    /** The block editor gets the same fonts and colours, so posts look there as they do on the site. */
    public function enqueue_editor() {
        $url = plugin_dir_url(__FILE__);
        wp_enqueue_style('ay-site-style-fonts', $url . 'fonts.css', [], self::VERSION);
        wp_add_inline_style('ay-site-style-fonts', $this->variables());
    }

    /**
     * The colours as --ays-* variables, and Astra's nine palette colours (--ast-global-color-0..8) set
     * from them, so everything Astra colours from its palette follows. Astra 4.8.9 swapped slots 4/5 and
     * 6/7; sites that started on an older Astra keep the old order, so the order is read from Astra.
     */
    private function variables() {
        $c = self::COLORS;
        $new_order = !class_exists('Astra_Dynamic_CSS') || !method_exists('Astra_Dynamic_CSS', 'astra_4_8_9_compatibility')
            || Astra_Dynamic_CSS::astra_4_8_9_compatibility();
        $palette = [
            $c['accent'],      // 0 brand: links, accents
            $c['brown'],       // 1 alternate brand: hover
            $c['ink-strong'],  // 2 headings
            $c['ink'],         // 3 text
            $new_order ? $c['paper'] : $c['panel'],      // primary background (content)
            $new_order ? $c['panel'] : $c['paper'],      // secondary background (page, boxes)
            $new_order ? $c['brown-deep'] : $c['rule'],  // alternate background (dark)
            $new_order ? $c['rule'] : $c['brown-deep'],  // subtle background, borders
            $c['muted'],       // 8 other supporting
        ];
        $css = ':root{';
        foreach ($c as $name => $value) $css .= "--ays-$name:$value;";
        foreach ($palette as $i => $value) $css .= "--ast-global-color-$i:$value;";
        return $css . '}';
    }
}

new AY_Site_Style();
