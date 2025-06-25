/**
 * Copyright(c) Live2D Inc. All rights reserved.
 *
 * Use of this source code is governed by the Live2D Open Software license
 * that can be found at https://www.live2d.com/eula/live2d-open-software-license-agreement_en.html.
 */

import { CubismMatrix44 } from '@framework/math/cubismmatrix44';
import { ACubismMotion } from '@framework/motion/acubismmotion';
import { csmVector } from '@framework/type/csmvector';

import * as LAppDefine from './lappdefine';
import { LAppModel } from './lappmodel';
import { LAppPal } from './lapppal';
import { LAppSubdelegate } from './lappsubdelegate';

/**
 * サンプルアプリケーションにおいてCubismModelを管理するクラス
 * モデル生成と破棄、タップイベントの処理、モデル切り替えを行う。
 */

export class LAppLive2DManager {
  /**
   * 現在のシーンで保持しているすべてのモデルを解放する
   */
  private releaseAllModel(): void {
    this._models.clear();
  }

  /**
   * 画面をドラッグした時の処理
   *
   * @param x 画面のX座標
   * @param y 画面のY座標
   */
  public onDrag(x: number, y: number): void {
    const model: LAppModel = this._models.at(0);
    if (model) {
      model.setDragging(x, y);
    }
  }

  /**
   * 画面をタップした時の処理
   *
   * @param x 画面のX座標
   * @param y 画面のY座標
   */


  private onModeChange(e: Event) {
    const { mode, id } = (e as CustomEvent).detail;
    const model: LAppModel = this._models.at(0);
    
    switch(mode){
      case "intro":
        this.play_multiple_audio_sequential("intro", model);
        break;
      case "story":
        this.play_multiple_audio_sequential("The_Boy_Who_Cried_Wolf", model);
        break;
      case "news_ready":
        this.play_multiple_audio_sequential_custom(id, model);
        break;
      case "knowledge":
        this.play_multiple_audio_sequential("boiled_egg", model);
        break;
      case "custom_ready":
        this.play_multiple_audio_sequential_custom(id, model);
        break;
      case "talk_ready":
        this.play_multiple_audio_sequential_custom(id, model);
        break;
      default:
    }
  }
  

  // Kami fix 字幕

  private subtitle = document.getElementById("subtitle")!;

  private showSubtitle(text: string) {
    this.subtitle.textContent = text;
    this.subtitle.style.opacity = "1";
  }

  private hideSubtitle() {
    this.subtitle.style.opacity = "0";
  }

  private async loadAndPlaySubtitles(fileUrl: string, seq: number) {
    try {
      const response = await fetch(fileUrl);
      if (!response.ok) throw new Error("Failed to load json file");

      const data = await response.json();
      const matched = data.find((item: any) => item.seq === seq);
      if (!matched) {
        console.error(`❌ 找不到 seq: ${seq} 對應的句子`);
        return;
      }

      const line = matched.sentence;
      this.showSubtitle(line);

    } catch (err) {
      console.error(err);
    }
  }

  // Kami Fix 播放音訊
  public currentAudio: HTMLAudioElement | null = null;
  public reset: boolean = false;

  public async play_multiple_audio_sequential(id: string, model:LAppModel) {
    this.reset = false;
    let len = await this.loadLength(`/asset/exp_data/${id}.json`)
    for(let i = 0 ; i < len ; i++){
      if (this.reset) break;
      const audio_fileUrl = `/asset/audio/output_${id}_${i}.wav`;

      await this.loadAndPlaySubtitles(`/asset/exp_data/${id}.json`, i)
      await this.changeExpression(`/asset/exp_data/${id}.json`, i, model);

      const success = await this.playAudio(audio_fileUrl, model);
      if (!success) {
        LAppPal.printMessage(`[APP]audio play fault, ${id} sequence ${i} data lost`);
        break;
      }
    }
  }

  public async play_multiple_audio_sequential_custom(id: string, model:LAppModel) {
    this.reset = false;
    let len = await this.loadLength(`https://aivtuber-production.up.railway.app/text/output_${id}.json`)
    for(let i = 0 ; i < len ; i++){
      if (this.reset) break;
      console.log(`print ${i} times`);
      const audio_fileUrl = `https://aivtuber-production.up.railway.app/audio/output_${id}_${i}.wav`;

      await this.loadAndPlaySubtitles(`https://aivtuber-production.up.railway.app/text/output_${id}.json`, i)
      await this.changeExpression(`https://aivtuber-production.up.railway.app/text/output_${id}.json`, i, model);

      const success = await this.playAudio(audio_fileUrl, model);
      if (!success) {
        LAppPal.printMessage(`[APP]audio play fault, ${id} sequence ${i} data lost or is ended`);
        break;
      }
    }
  }

  private async loadLength(fileUrl: string): Promise<number> {
    try {
      const response = await fetch(fileUrl);
      if (!response.ok) {
        throw new Error(`無法讀取 JSON 檔案: ${fileUrl}`);
      }

      const data = await response.json();
      
      if (!Array.isArray(data)) {
        console.error("JSON 資料不是陣列格式");
        return 0;
      }

      const len = data.length;
      return len;
    } catch (err) {
      console.error("發生錯誤：", err);
      return 0;
    }
  }

  private async changeExpression(fileUrl: string, seq: number, model: LAppModel) {
    try {
      const response = await fetch(fileUrl);
      if (!response.ok) {
        console.error(`無法讀取 JSON 檔案: ${fileUrl}`);
        return;
      }

      const data = await response.json();

      // 根據 seq 找出對應表情名稱
      const matched = data.find((item: any) => item.seq === seq);
      if (!matched) {
        console.error(`找不到 seq: ${seq} 對應的表情`);
        return;
      }

      const expName = matched.exp;

      let exp_id = 0;
      const happyMotion = [2, 3, 4, 6];
      const neutralMotion = [0, 1];
      switch(expName){
        case "joy":
          exp_id = happyMotion[Math.floor(Math.random() * happyMotion.length)];
          console.log("Emotion : joy");
          break;
        case "anger":
          exp_id = 7;
          console.log("Emotion : anger");
          break;
        case "neutral":
          exp_id = neutralMotion[Math.floor(Math.random() * happyMotion.length)];
          console.log("Emotion : neutral");
          break;
        case "surprise":
          exp_id = 5;
          console.log("Emotion : surprise");
          break;
        case "disgust":
          exp_id = 8;
          console.log("Emotion : disgust");
          break;
        case "fear":
          exp_id = 8;
          console.log("Emotion : fear");
          break;
        case "sadness":
          exp_id = 8;
          console.log("Emotion : sadness");
          break;
        default:
          exp_id = 0;
          console.log(`Emotion : ${expName}`);
          break;
      }

      // 播放表情對應的 motion
      model.startMotion(
        LAppDefine.MotionGroupIdle,
        exp_id,
        LAppDefine.PriorityNormal,
        this.finishedMotion,
        this.beganMotion
      );
    } catch (error) {
      console.error(`讀取 JSON 時發生錯誤:`, error);
    }
  }


  private playAudio(url: string, model: LAppModel): Promise<boolean> {
    return new Promise((resolve) => {
      if (this.reset) {
        resolve(false);
        return;
      }
      this.currentAudio = new Audio(url);

      this.currentAudio.addEventListener('canplaythrough', async() => {
        if (this.reset){
          this.currentAudio.pause();
          this.hideSubtitle();
          resolve(false);
          return
        }
        model._wavFileHandler.start(url);
        this.currentAudio.play();
      });

      this.currentAudio.addEventListener('ended', () => {
        resolve(true);
        this.hideSubtitle();
      });

      this.currentAudio.addEventListener('error', () => {
        resolve(false);
        this.hideSubtitle();
      });
    });
  }

  public detectMode(){

  }

  public onTap(x: number, y: number): void {
    if (LAppDefine.DebugLogEnable) {
      LAppPal.printMessage(
        `[APP]tap point: {x: ${x.toFixed(2)} y: ${y.toFixed(2)}}`
      );
    }

    const model: LAppModel = this._models.at(0);

    if (model.hitTest(LAppDefine.HitAreaNameHead, x, y)) {
      if (LAppDefine.DebugLogEnable) {
        LAppPal.printMessage(`[APP]hit area: [${LAppDefine.HitAreaNameHead}]`);
      }
      model.setRandomExpression();
    } else if (model.hitTest(LAppDefine.HitAreaNameBody, x, y)) {
      if (LAppDefine.DebugLogEnable) {
        LAppPal.printMessage(`[APP]hit area: [${LAppDefine.HitAreaNameBody}]`);
      }
      // Kami Fix
      model.startMotion(
        LAppDefine.MotionGroupIdle,
        5,
        LAppDefine.PriorityNormal,
        this.finishedMotion,
        this.beganMotion
      );
      // model.startRandomMotion(
      //   LAppDefine.MotionGroupTapBody,
      //   LAppDefine.PriorityNormal,
      //   this.finishedMotion,
      //   this.beganMotion
      // );
    }
  }

  /**
   * 画面を更新するときの処理
   * モデルの更新処理及び描画処理を行う
   */
  public onUpdate(): void {
    const { width, height } = this._subdelegate.getCanvas();

    const projection: CubismMatrix44 = new CubismMatrix44();
    const model: LAppModel = this._models.at(0);

    if (model.getModel()) {
      if (model.getModel().getCanvasWidth() > 1.0 && width < height) {
        // 横に長いモデルを縦長ウィンドウに表示する際モデルの横サイズでscaleを算出する
        model.getModelMatrix().setWidth(2.0);
        projection.scale(1.0, width / height);
      } else {
        projection.scale(height / width, 1.0);
      }
      // 必要があればここで乗算
      if (this._viewMatrix != null) {
        projection.multiplyByMatrix(this._viewMatrix);
      }
    }


    model.update();
    model.draw(projection); // 参照渡しなのでprojectionは変質する。
  }

  /**
   * 次のシーンに切りかえる
   * サンプルアプリケーションではモデルセットの切り替えを行う。
   */
  public nextScene(): void {
    const no: number = (this._sceneIndex + 1) % LAppDefine.ModelDirSize;
    this.changeScene(no);
  }

  /**
   * シーンを切り替える
   * サンプルアプリケーションではモデルセットの切り替えを行う。
   * @param index
   */
  private changeScene(index: number): void {
    this._sceneIndex = index;

    if (LAppDefine.DebugLogEnable) {
      LAppPal.printMessage(`[APP]model index: ${this._sceneIndex}`);
    }

    // ModelDir[]に保持したディレクトリ名から
    // model3.jsonのパスを決定する。
    // ディレクトリ名とmodel3.jsonの名前を一致させておくこと。
    const model: string = LAppDefine.ModelDir[index];
    const modelPath: string = LAppDefine.ResourcesPath + model + '/';
    let modelJsonName: string = LAppDefine.ModelDir[index];
    modelJsonName += '.model3.json';

    this.releaseAllModel();
    const instance = new LAppModel();
    instance.setSubdelegate(this._subdelegate);
    instance.loadAssets(modelPath, modelJsonName);
    this._models.pushBack(instance);
  }

  public setViewMatrix(m: CubismMatrix44) {
    for (let i = 0; i < 16; i++) {
      this._viewMatrix.getArray()[i] = m.getArray()[i];
    }
  }

  /**
   * モデルの追加
   */
  public addModel(sceneIndex: number = 0): void {
    this._sceneIndex = sceneIndex;
    this.changeScene(this._sceneIndex);
  }

  /**
   * コンストラクタ
   */
  public constructor() {
    this._subdelegate = null;
    this._viewMatrix = new CubismMatrix44();
    this._models = new csmVector<LAppModel>();
    this._sceneIndex = 0;
    // 監聽自訂事件
    window.addEventListener("modeChange", this.onModeChange.bind(this));
    window.addEventListener("customReady", (e) => {
      const id = (e as CustomEvent).detail.id;
      console.log("收到 customReady 事件，id:", id);
      window.dispatchEvent(new CustomEvent("modeChange", {
        detail: {
          mode: "custom_ready",
          id: id
        }
      }));
    });
    window.addEventListener("talkReady", (e) => {
      const id = (e as CustomEvent).detail.id;
      console.log("收到 talkReady 事件，id:", id);
      window.dispatchEvent(new CustomEvent("modeChange", {
        detail: {
          mode: "talk_ready",
          id: id
        }
      }));
    });
    window.addEventListener("newsReady", (e) => {
      const id = (e as CustomEvent).detail.id;
      console.log("收到 newsReady 事件，id:", id);
      window.dispatchEvent(new CustomEvent("modeChange", {
        detail: {
          mode: "news_ready",
          id: id
        }
      }));
    });
  }

  /**
   * 解放する。
   */
  public release(): void {}

  /**
   * 初期化する。
   * @param subdelegate
   */
  public initialize(subdelegate: LAppSubdelegate): void {
    this._subdelegate = subdelegate;
    this.changeScene(this._sceneIndex);
  }

  /**
   * 自身が所属するSubdelegate
   */
  private _subdelegate: LAppSubdelegate;

  _viewMatrix: CubismMatrix44; // モデル描画に用いるview行列
  _models: csmVector<LAppModel>; // モデルインスタンスのコンテナ
  private _sceneIndex: number; // 表示するシーンのインデックス値

  // モーション再生開始のコールバック関数
  beganMotion = (self: ACubismMotion): void => {
    LAppPal.printMessage('Motion Began:');
    console.log(self);
  };
  // モーション再生終了のコールバック関数
  finishedMotion = (self: ACubismMotion): void => {
    LAppPal.printMessage('Motion Finished:');
    console.log(self);
  };
}
