// 密码强度校验工具
// 规则：
// 1. 不能横向/纵向键盘连续三个字符
// 2. 数字/字母不能连续或相同三个
// 3. 不能包含用户名中任意连续三个字符
// 4. 只支持英文符号，过滤中文符号
// 5. 长度 5-16 位，至少包含数字、小写字母、大写字母、特殊字符中三种

const allChinaChar = [
  "·","【","】","；","：","'","“","”","‘","，","。",
  "、","？","《","》","！","￥","…","（","）","—",
]

const charTable1 = [
  ["`","1","2","3","4","5","6","7","8","9","0","-","=",""],
  ["","q","w","e","r","t","y","u","i","o","p","[","]","\\"],
  ["","a","s","d","f","g","h","j","k","l",";","'","",""],
  ["","z","x","c","v","b","n","m",",",".","/","","",""],
]

const charTable2 = [
  ["~","!","@","#","$","%","^","&","*","(",")",  "_","+",""],
  ["","q","w","e","r","t","y","u","i","o","p","{","}","|"],
  ["","a","s","d","f","g","h","j","k","l",":",'"',"",""],
  ["","z","x","c","v","b","n","m","<",">","?","","",""],
]

function validateFormat(val, min = 5, max = 16) {
  if (val.length < min || val.length > max) return false
  const hasLower   = /[a-z]/.test(val)
  const hasUpper   = /[A-Z]/.test(val)
  const hasDigit   = /\d/.test(val)
  const hasSpecial = /[`[\]!@#$%^&*()\-=;_+'/,.?":{}|<>\\]/.test(val)
  let count = 0
  if (hasLower)   count++
  if (hasUpper)   count++
  if (hasDigit)   count++
  if (hasSpecial) count++
  return count >= 3
}

const isHasChinaCharFun = (str) => allChinaChar.some(c => str.includes(c))

function checkNoChinese(str) {
  return /^[^一-龥]+$/.test(str)
}

function overlappingSplitByThree(str, flag = true) {
  const result = []
  for (let i = 0; i <= str.length - 3; i++) result.push(str.slice(i, i + 3))
  return flag
    ? [...result, ...overlappingSplitByThree(str.split('').reverse().join(''), false)]
    : result
}

let _charAll = null

function getCharAll() {
  if (_charAll) return _charAll
  let charAll = []

  // 横向（正序 + 反序）
  charTable1.concat(charTable2).forEach(row => {
    charAll.push(row.join(''), [...row].reverse().join(''))
  })

  // 反斜杠纵向 \
  for (let i = 0; i < charTable1[0].length; i++) {
    const sb1 = charTable1.map(r => r[i])
    const sb2 = charTable2.map(r => r[i])
    if (sb1.join('').length >= 3) {
      charAll.push(sb1.join(''), [...sb1].reverse().join(''))
      charAll.push(sb2.join(''), [...sb2].reverse().join(''))
    }
  }

  // 正斜杠纵向 /
  for (let i = 0; i < charTable1[0].length; i++) {
    const sb1 = [], sb2 = []
    charTable1.forEach((row, idx) => { if (i - idx >= 0) sb1.push(row[i - idx]) })
    charTable2.forEach((row, idx) => { if (i - idx >= 0) sb2.push(row[i - idx]) })
    if (sb1.join('').length >= 3) {
      charAll.push(sb1.join(''), [...sb1].reverse().join(''))
      charAll.push(sb2.join(''), [...sb2].reverse().join(''))
    }
  }

  // 26 字母连续、数字连续、相同字符
  const chart26 = 'abcdefghijklmnopqrstuvwxyz'
  const baseStr = chart26 + '1234567890'
  const sameList = baseStr.split('').map(c => c + c + c)

  charAll.push(chart26, ...sameList)

  // 将已有超过三位的字符串切成三位组合
  const expanded = []
  charAll.forEach(item => {
    if (item.length > 3) expanded.push(...overlappingSplitByThree(item))
  })
  charAll.push(...expanded)

  // 去重
  charAll = [...new Set(charAll)]

  // 小键盘斜向
  charAll.push('147','741','258','852','369','963')

  _charAll = charAll
  return charAll
}

/**
 * 密码校验主函数
 * @param {string} password
 * @param {string} username
 * @param {number} min 最小长度，默认 5
 * @param {number} max 最大长度，默认 16
 * @returns {{ flag: boolean, message?: string }}
 */
export function checkPasswordFun(password, username, min = 5, max = 16) {
  if (!username || username.trim() === '')
    return { flag: false, message: '请输入用户名' }

  if (username.length < 5)
    return { flag: false, message: '用户名最小长度为 5' }

  if (!password || password.trim() === '')
    return { flag: false, message: '请输入密码' }

  if (!checkNoChinese(password))
    return { flag: false, message: '密码中不能包含中文' }

  if (!validateFormat(password, min, max))
    return { flag: false, message: `密码长度为 ${min}-${max} 位，数字、小写字母、大写字母、特殊字符至少包含三种` }

  const pwd = password.toLowerCase()
  const usr = username.toLowerCase()

  if (isHasChinaCharFun(pwd))
    return { flag: false, message: '密码不能包含中文特殊符号' }

  // 密码自身不能有连续三位重复片段
  const pwdList = overlappingSplitByThree(pwd, false)
  if ([...new Set(pwdList)].length !== pwdList.length)
    return { flag: false, message: '密码不能包含连续相同的三位字符' }

  // 密码不能包含用户名中任意连续三位
  const usrList = overlappingSplitByThree(usr, false)
  const combined = [...pwdList, ...usrList]
  if ([...new Set(combined)].length !== combined.length)
    return { flag: false, message: '密码不能包含用户名中连续三位字符' }

  // 键盘横竖斜连续检测
  const charAll = getCharAll()
  if (charAll.some(seq => pwd.includes(seq)))
    return { flag: false, message: '密码不能包含键盘横向/纵向/斜向连续三位字符' }

  return { flag: true }
}
