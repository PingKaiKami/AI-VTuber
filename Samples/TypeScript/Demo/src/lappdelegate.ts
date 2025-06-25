/**
 * Copyright(c) Live2D Inc. All rights reserved.
 *
 * Use of this source code is governed by the Live2D Open Software license
 * that can be found at https://www.live2d.com/eula/live2d-open-software-license-agreement_en.html.
 */

import { csmVector } from '@framework/type/csmvector';
import { CubismFramework, Option } from '@framework/live2dcubismframework';
import * as LAppDefine from './lappdefine';
import { LAppPal } from './lapppal';
import { LAppSubdelegate } from './lappsubdelegate';
import { CubismLogError } from '@framework/utils/cubismdebug';

export let s_instance: LAppDelegate = null;
export let currentMode: string = "default";
import { AudioRecorder } from './record';

/**
 * アプリケーションクラス。
 * Cubism SDKの管理を行う。
 */

export class LAppDelegate {
  /**
   * クラスのインスタンス（シングルトン）を返す。
   * インスタンスが生成されていない場合は内部でインスタンスを生成する。
   *
   * @return クラスのインスタンス
   */
  
  public static getInstance(): LAppDelegate {
    if (s_instance == null) {
      s_instance = new LAppDelegate();
    }

    return s_instance;
  }
  
  /**
   * クラスのインスタンス（シングルトン）を解放する。
   */
  public static releaseInstance(): void {
    if (s_instance != null) {
      s_instance.release();
    }

    s_instance = null;
  }

  /**
   * ポインタがアクティブになるときに呼ばれる。
   */
  private onPointerBegan(e: PointerEvent): void {
    for (
      let ite = this._subdelegates.begin();
      ite.notEqual(this._subdelegates.end());
      ite.preIncrement()
    ) {
      ite.ptr().onPointBegan(e.pageX, e.pageY);
    }
  }

  /**
   * ポインタが動いたら呼ばれる。
   */
  private onPointerMoved(e: PointerEvent): void {
    for (
      let ite = this._subdelegates.begin();
      ite.notEqual(this._subdelegates.end());
      ite.preIncrement()
    ) {
      ite.ptr().onPointMoved(e.pageX, e.pageY);
    }
  }

  /**
   * ポインタがアクティブでなくなったときに呼ばれる。
   */
  private onPointerEnded(e: PointerEvent): void {
    for (
      let ite = this._subdelegates.begin();
      ite.notEqual(this._subdelegates.end());
      ite.preIncrement()
    ) {
      ite.ptr().onPointEnded(e.pageX, e.pageY);
    }
  }

  /**
   * ポインタがキャンセルされると呼ばれる。
   */
  private onPointerCancel(e: PointerEvent): void {
    for (
      let ite = this._subdelegates.begin();
      ite.notEqual(this._subdelegates.end());
      ite.preIncrement()
    ) {
      ite.ptr().onTouchCancel(e.pageX, e.pageY);
    }
  }

  /**
   * Resize canvas and re-initialize view.
   */
  public onResize(): void {
    for (let i = 0; i < this._subdelegates.getSize(); i++) {
      this._subdelegates.at(i).onResize();
    }
  }

  /**
   * 実行処理。
   */
  public run(): void {
    // メインループ
    const loop = (): void => {
      // インスタンスの有無の確認
      if (s_instance == null) {
        return;
      }

      // 時間更新
      LAppPal.updateTime();

      for (let i = 0; i < this._subdelegates.getSize(); i++) {
        this._subdelegates.at(i).update();
      }

      // ループのために再帰呼び出し
      requestAnimationFrame(loop);
    };
    loop();
  }

  /**
   * 解放する。
   */
  private release(): void {
    this.releaseEventListener();
    this.releaseSubdelegates();

    // Cubism SDKの解放
    CubismFramework.dispose();

    this._cubismOption = null;
  }

  /**
   * イベントリスナーを解除する。
   */
  private releaseEventListener(): void {
    document.removeEventListener('pointerup', this.pointBeganEventListener);
    this.pointBeganEventListener = null;
    document.removeEventListener('pointermove', this.pointMovedEventListener);
    this.pointMovedEventListener = null;
    document.removeEventListener('pointerdown', this.pointEndedEventListener);
    this.pointEndedEventListener = null;
    document.removeEventListener('pointerdown', this.pointCancelEventListener);
    this.pointCancelEventListener = null;
  }

  /**
   * Subdelegate を解放する
   */
  private releaseSubdelegates(): void {
    for (
      let ite = this._subdelegates.begin();
      ite.notEqual(this._subdelegates.end());
      ite.preIncrement()
    ) {
      ite.ptr().release();
    }

    this._subdelegates.clear();
    this._subdelegates = null;
  }

  /**
   * APPに必要な物を初期化する。
   */
  public initialize(): boolean {
    this.initializeHtml();
    // Cubism SDKの初期化
    this.initializeCubism();

    this.initializeSubdelegates();
    this.initializeEventListener();
    
    return true;
  }

  // Kami Fix
  private _audioRecorder: AudioRecorder;

  private initializeHtml(){
    const menuToggle = document.getElementById("menu-toggle") as HTMLButtonElement;
    const sideMenu = document.getElementById("sideMenu") as HTMLElement;
    const customInputContainer = document.getElementById("customInputContainer")!;
    const customTextInput = document.getElementById("customTextInput") as HTMLTextAreaElement;
    const submitButton = document.getElementById("submitCustomText")!;
    const recordButton = document.getElementById("recordButton")!;
    let isRecording = false;

    recordButton.addEventListener("click", () => {
      isRecording = !isRecording;

      if (isRecording) {
        recordButton.classList.add("recording");
        console.log("開始錄音");
  
        this._audioRecorder = new AudioRecorder();
        this._audioRecorder.startRecording((audioBlob) => {
          const formData = new FormData();
          formData.append('audio', audioBlob, 'recording.webm');
  
          fetch('https://aivtuber-production.up.railway.app/audio', {
            method: 'POST',
            body: formData,
          }).then(res => res.json())
            .then(data => {
              if(data.success){
                console.log("已儲存音檔：", data.path);
                // talk ready
                window.dispatchEvent(new CustomEvent("talkReady", { detail: { id: data.unique_id } }));
              }
              else {
                console.error("儲存失敗：", data.error);
              }
            })
            .catch(err => console.error('上傳錯誤:', err));
        });

      } else {
        recordButton.classList.remove("recording");
        console.log("停止錄音");
        this._audioRecorder.stopRecording()
      }
    });

    if (!menuToggle || !sideMenu) {
      console.warn("⚠️ 找不到部分 HTML 元素，初始化選單失敗");
      return;
    }

    menuToggle.addEventListener("click", () => {
      sideMenu.classList.toggle("active");
    });

    document.querySelectorAll("#sideMenu button[data-mode]")?.forEach(btn => {
      btn.addEventListener("click", () => {
        const mode = (btn as HTMLElement).dataset.mode || "";

        switch(mode){
          case "custom":
            customInputContainer.style.display = "block";
            break;
          case "talk":
            recordButton.style.display = "flex";
            break;
          case "news":
            fetch('https://aivtuber-production.up.railway.app/trigger/get_news', {
            method: 'POST',
          })
          .then(res => res.json())
          .then(data => {
            if (data.success) {
              console.log("已觸發後端 get_news");
              // news ready
              window.dispatchEvent(new CustomEvent("newsReady", { detail: { id: data.unique_id } }));
            } else {
              console.error("後端回傳錯誤");
            }
          })
          .catch(err => {
            console.error("發送失敗", err);
          });
          
          default:
            customInputContainer.style.display = "none";
            recordButton.style.display = "none";
        }
      });
    });

    function setMode(mode: string) {
      currentMode = mode;
      console.log("目前模式為:", currentMode);
      const event = new CustomEvent("modeChange", {
        detail: { mode: mode }
      });
      window.dispatchEvent(event);
    }

    document.querySelectorAll("[data-mode]").forEach(btn => {
      btn.addEventListener("click", () => {
        const mode = (btn as HTMLElement).dataset.mode!;
        sideMenu.classList.toggle("active");
        setMode(mode);
      });
    });
      // 使用者送出自製文本時
    submitButton.addEventListener("click", () => {
      const userText = customTextInput.value.trim();
      if (userText) {
        console.log("使用者輸入的自製文本：", userText);

        const formData = new FormData();
        formData.append("text", userText);

        fetch('https://aivtuber-production.up.railway.app/text', {
          method: 'POST',
          body: formData
        })
          .then(res => res.json())
          .then(data => {
            if (data.success) {
              console.log("已儲存文字檔：", data.filename);
              // custom ready
              window.dispatchEvent(new CustomEvent("customReady", { detail: { id: data.unique_id } }));
              
            } else {
              console.error("儲存失敗：", data.error);
            }
          })
          .catch(err => {
            console.error("傳送失敗：", err);
          });

        // 關閉輸入區
        customInputContainer.style.display = "none";
        customTextInput.value = "";
      }
    });
  }

  /**
   * イベントリスナーを設定する。
   */
  private initializeEventListener(): void {
    this.pointBeganEventListener = this.onPointerBegan.bind(this);
    this.pointMovedEventListener = this.onPointerMoved.bind(this);
    this.pointEndedEventListener = this.onPointerEnded.bind(this);
    this.pointCancelEventListener = this.onPointerCancel.bind(this);

    // ポインタ関連コールバック関数登録
    document.addEventListener('pointerdown', this.pointBeganEventListener, {
      passive: true
    });
    document.addEventListener('pointermove', this.pointMovedEventListener, {
      passive: true
    });
    document.addEventListener('pointerup', this.pointEndedEventListener, {
      passive: true
    });
    document.addEventListener('pointercancel', this.pointCancelEventListener, {
      passive: true
    });
  }

  /**
   * Cubism SDKの初期化
   */
  private initializeCubism(): void {
    LAppPal.updateTime();

    // setup cubism
    this._cubismOption.logFunction = LAppPal.printMessage;
    this._cubismOption.loggingLevel = LAppDefine.CubismLoggingLevel;
    CubismFramework.startUp(this._cubismOption);

    // initialize cubism
    CubismFramework.initialize();
  }

  /**
   * Canvasを生成配置、Subdelegateを初期化する
   */
  private initializeSubdelegates(): void {
    let width: number = 100;
    let height: number = 100;
    if (LAppDefine.CanvasNum > 3) {
      const widthunit: number = Math.ceil(Math.sqrt(LAppDefine.CanvasNum));
      const heightUnit = Math.ceil(LAppDefine.CanvasNum / widthunit);
      width = 100.0 / widthunit;
      height = 100.0 / heightUnit;
    } else {
      width = 100.0 / LAppDefine.CanvasNum;
    }

    this._canvases.prepareCapacity(LAppDefine.CanvasNum);
    this._subdelegates.prepareCapacity(LAppDefine.CanvasNum);
    for (let i = 0; i < LAppDefine.CanvasNum; i++) {
      const canvas = document.createElement('canvas');
      this._canvases.pushBack(canvas);
      canvas.style.width = `${width}vw`;
      canvas.style.height = `${height}vh`;

      // キャンバスを DOM に追加
      document.body.appendChild(canvas);
    }

    for (let i = 0; i < this._canvases.getSize(); i++) {
      const subdelegate = new LAppSubdelegate();
      subdelegate.initialize(this._canvases.at(i));
      this._subdelegates.pushBack(subdelegate);
    }

    for (let i = 0; i < LAppDefine.CanvasNum; i++) {
      if (this._subdelegates.at(i).isContextLost()) {
        CubismLogError(
          `The context for Canvas at index ${i} was lost, possibly because the acquisition limit for WebGLRenderingContext was reached.`
        );
      }
    }
  }

  /**
   * Privateなコンストラクタ
   */
  private constructor() {
    this._cubismOption = new Option();
    this._subdelegates = new csmVector<LAppSubdelegate>();
    this._canvases = new csmVector<HTMLCanvasElement>();
  }

  /**
   * Cubism SDK Option
   */
  private _cubismOption: Option;

  /**
   * 操作対象のcanvas要素
   */
  private _canvases: csmVector<HTMLCanvasElement>;

  /**
   * Subdelegate
   */
  private _subdelegates: csmVector<LAppSubdelegate>;

  /**
   * 登録済みイベントリスナー 関数オブジェクト
   */
  private pointBeganEventListener: (this: Document, ev: PointerEvent) => void;

  /**
   * 登録済みイベントリスナー 関数オブジェクト
   */
  private pointMovedEventListener: (this: Document, ev: PointerEvent) => void;

  /**
   * 登録済みイベントリスナー 関数オブジェクト
   */
  private pointEndedEventListener: (this: Document, ev: PointerEvent) => void;

  /**
   * 登録済みイベントリスナー 関数オブジェクト
   */
  private pointCancelEventListener: (this: Document, ev: PointerEvent) => void;
}
